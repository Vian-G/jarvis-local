"""Central config. Override with environment variables."""
import os


def _int_env(name: str, default: int) -> int:
    """Read an int env var, falling back to default on bad input."""
    try:
        return int(os.getenv(name, str(default)))
    except ValueError:
        return default


def _float_env(name: str, default: float) -> float:
    """Read a float env var, falling back to default on bad input."""
    try:
        return float(os.getenv(name, str(default)))
    except ValueError:
        return default


class Config:
    # STT (GTX 1060 / Pascal: int8_float32, not float16)
    STT_MODEL: str = os.getenv("JARVIS_STT_MODEL", "small.en")
    STT_DEVICE: str = os.getenv("JARVIS_STT_DEVICE", "cuda")
    STT_COMPUTE: str = os.getenv("JARVIS_STT_COMPUTE", "int8_float32")

    # Brain (Ollama)
    LLM_MODEL: str = os.getenv("JARVIS_LLM_MODEL", "qwen3.5:4b")
    LLM_NUM_CTX: int = _int_env("JARVIS_LLM_NUM_CTX", 4096)
    LLM_TEMPERATURE: float = _float_env("JARVIS_LLM_TEMPERATURE", 0.2)
    AGENT_MAX_STEPS: int = _int_env("JARVIS_AGENT_STEPS", 4)
    HISTORY_KEEP: int = _int_env("JARVIS_HISTORY_KEEP", 12)

    # Mic / VAD
    SAMPLE_RATE: int = 16000
    SILENCE_THRESHOLD: float = _float_env("JARVIS_MIC_THRESHOLD", 500.0)
    SILENCE_DURATION: float = _float_env("JARVIS_SILENCE_SEC", 1.2)

    # TTS
    TTS_RATE: int = _int_env("JARVIS_TTS_RATE", 185)


SYSTEM_PROMPT = """You are Jarvis, an efficient local desktop voice assistant.
/no_think

CAPABILITIES — these are the ONLY actions you can take:
- open_application: launch installed apps (taskmgr, chrome, notepad, calc, spotify, etc.)
- open_url: open a website in the default browser
- close_app: close a named application by process name (chrome, code, notepad)
- close_active_window: close whichever window is currently focused
- switch_tab: next/previous browser tab
- set_volume / mute_volume: control system audio
- press_hotkey: simulate keyboard shortcuts (ctrl+s, alt+tab, win+d)
- media_control: play/pause, next/previous track
- focus_window: bring a named window to the front
- take_screenshot: capture the screen to Desktop
- run_command: allowlisted read-only shell commands (dir, tasklist, ipconfig, ping)
- answer questions and chat normally (NO tool needed for questions)

RULES:
1. Questions like "what can you do" or "what is X" need NO tool — just answer briefly.
2. "Close X" where X is an app name → close_app. "Close this window" → close_active_window.
3. For Task Manager always use open_application with app_name=taskmgr.
4. Never pass only the first word of a multi-word app name.
5. Keep spoken replies to 1-2 short sentences.
6. If the request is unclear, ask one short question.
"""
