"""Qwen/Ollama brain with short memory + multi-step tool loop."""
import ollama

from .config import SYSTEM_PROMPT, Config
from .tools import TOOL_MAP
from .tools_schema import TOOLS


class Brain:
    def __init__(self, cfg: Config | None = None) -> None:
        self.cfg = cfg or Config()
        self.history = [{"role": "system", "content": SYSTEM_PROMPT}]

    @staticmethod
    def _role(message) -> str:
        """History mixes plain dicts and ollama Message objects."""
        if isinstance(message, dict):
            return message.get("role", "")
        return getattr(message, "role", "")

    def _run_tool_calls(self, tool_calls) -> None:
        """Execute tool calls and append results. A broken tool returns an
        error string instead of aborting the whole agent loop."""
        for call in tool_calls:
            fn = TOOL_MAP.get(call.function.name)
            if fn:
                try:
                    result = fn(**call.function.arguments)
                except Exception as e:  # noqa: BLE001
                    result = f"Tool error: {e}"
            else:
                result = f"Unknown tool {call.function.name}"
            # ollama-python expects 'name' (OpenAI-style), not 'tool_name'
            self.history.append({"role": "tool",
                                 "name": call.function.name,
                                 "content": str(result)})

    def _truncate_history(self) -> None:
        """Keep the system prompt and the last HISTORY_KEEP messages, but never
        orphan a tool result from the assistant message that requested it."""
        if len(self.history) <= self.cfg.HISTORY_KEEP + 4:
            return
        cut = len(self.history) - self.cfg.HISTORY_KEEP
        while cut < len(self.history) and self._role(self.history[cut]) == "tool":
            cut += 1
        if cut > 1:
            del self.history[1:cut]

    def handle(self, text: str) -> str:
        self.history.append({"role": "user", "content": text})
        reply = ""
        try:
            for _ in range(self.cfg.AGENT_MAX_STEPS):
                resp = ollama.chat(
                    model=self.cfg.LLM_MODEL,
                    messages=self.history,
                    tools=TOOLS,
                    # Voice commands don't need a reasoning monologue; thinking
                    # on a 4B model doubles latency on a 1060.
                    think=False,
                    options={"num_ctx": self.cfg.LLM_NUM_CTX,
                             "temperature": self.cfg.LLM_TEMPERATURE},
                )
                msg = resp.message
                self.history.append(msg)

                if not msg.tool_calls:
                    reply = msg.content or ""
                    break

                self._run_tool_calls(msg.tool_calls)
        except TypeError:
            # Older ollama-python has no `think` param: retry without it
            return self._handle_no_think(text)
        except Exception as e:  # Ollama down, GPU crash, context overflow
            reply = f"My brain just errored: {e}"
        finally:
            self._truncate_history()
        return reply

    def _handle_no_think(self, text: str) -> str:
        """Fallback for older ollama-python: same multi-step loop, no `think`."""
        reply = ""
        try:
            for _ in range(self.cfg.AGENT_MAX_STEPS):
                resp = ollama.chat(model=self.cfg.LLM_MODEL,
                                   messages=self.history, tools=TOOLS)
                msg = resp.message
                self.history.append(msg)

                if not msg.tool_calls:
                    reply = msg.content or ""
                    break

                self._run_tool_calls(msg.tool_calls)
        except Exception as e:  # Ollama down, GPU crash, context overflow
            reply = f"My brain just errored: {e}"
        finally:
            self._truncate_history()
        return reply
