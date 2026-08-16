"""Central config. Override with environment variables."""
import os


class Config:
    # STT (GTX 1060 / Pascal: int8_float32, not float16)
    STT_MODEL: str = os.getenv("JARVIS_STT_MODEL", "small.en")
    STT_DEVICE: str = os.getenv("JARVIS_STT_DEVICE", "cuda")
    STT_COMPUTE: str = os.getenv("JARVIS_STT_COMPUTE", "int8_float32")

    # Brain (Ollama)
    LLM_MODEL: str = os.getenv("JARVIS_LLM_MODEL", "qwen3.5:4b")
    LLM_NUM_CTX: int = int(os.getenv("JARVIS_LLM_NUM_CTX", "4096"))
    LLM_TEMPERATURE: float = float(os.getenv("JARVIS_LLM_TEMPERATURE", "0.2"))
    AGENT_MAX_STEPS: int = int(os.getenv("JARVIS_AGENT_STEPS", "4"))
    HISTORY_KEEP: int = int(os.getenv("JARVIS_HISTORY_KEEP", "12"))

    # Mic / VAD
    SAMPLE_RATE: int = 16000
    SILENCE_THRESHOLD: float = float(os.getenv("JARVIS_MIC_THRESHOLD", "500"))
    SILENCE_DURATION: float = float(os.getenv("JARVIS_SILENCE_SEC", "1.2"))

    # TTS
    TTS_RATE: int = int(os.getenv("JARVIS_TTS_RATE", "185"))


SYSTEM_PROMPT = """You are Jarvis, an efficient local desktop voice assistant.
Use tools for any OS/browser action. Keep spoken replies to 1-2 short sentences.
For Task Manager always call open_application with app_name=taskmgr.
Never pass only the first word of a multi-word app name.
If the request is unclear, ask one short question.
"""
