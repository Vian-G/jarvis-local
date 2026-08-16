"""Entry loop: DLLs -> models -> listen/handle/speak."""
import os
import warnings

from .bootstrap import add_nvidia_dlls

os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
warnings.filterwarnings("ignore", category=UserWarning)
add_nvidia_dlls()

from .audio import listen
from .config import Config
from .llm import Brain
from .stt import STT
from .tts import Speaker


def main() -> None:
    cfg = Config()
    print(f"[Jarvis] STT={cfg.STT_MODEL} ({cfg.STT_DEVICE}/{cfg.STT_COMPUTE}), LLM={cfg.LLM_MODEL}")
    stt = STT(cfg)
    brain = Brain(cfg)
    voice = Speaker(cfg)
    voice.say("Jarvis online.")
    while True:
        text = listen(stt, cfg)
        if not text:
            continue
        print(f"[You]: {text}")
        if text.lower() in {"stop", "quit", "exit", "goodbye"}:
            voice.say("Shutting down.")
            break
        reply = brain.handle(text)
        if reply:
            voice.say(reply)


if __name__ == "__main__":
    main()
