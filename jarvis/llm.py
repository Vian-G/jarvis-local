"""Qwen/Ollama brain with short memory + multi-step tool loop."""
import ollama

from .config import SYSTEM_PROMPT, Config
from .tools import TOOL_MAP
from .tools_schema import TOOLS


class Brain:
    def __init__(self, cfg: Config | None = None) -> None:
        self.cfg = cfg or Config()
        self.history = [{"role": "system", "content": SYSTEM_PROMPT}]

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

                for call in msg.tool_calls:
                    fn = TOOL_MAP.get(call.function.name)
                    result = fn(**call.function.arguments) if fn else f"Unknown tool {call.function.name}"
                    # ollama-python expects 'name' (OpenAI-style), not 'tool_name'
                    self.history.append({"role": "tool",
                                         "name": call.function.name,
                                         "content": str(result)})
        except TypeError:
            # Older ollama-python has no `think` param: retry without it
            return self._handle_no_think(text)
        except Exception as e:  # Ollama down, GPU crash, context overflow
            reply = f"My brain just errored: {e}"
        finally:
            if len(self.history) > self.cfg.HISTORY_KEEP + 4:
                del self.history[1:len(self.history) - self.cfg.HISTORY_KEEP]
        return reply

    def _handle_no_think(self, text: str) -> str:
        resp = ollama.chat(model=self.cfg.LLM_MODEL, messages=self.history, tools=TOOLS)
        msg = resp.message
        self.history.append(msg)
        if not msg.tool_calls:
            return msg.content or ""
        for call in msg.tool_calls:
            fn = TOOL_MAP.get(call.function.name)
            result = fn(**call.function.arguments) if fn else f"Unknown tool {call.function.name}"
            self.history.append({"role": "tool", "name": call.function.name,
                                 "content": str(result)})
        return ""
