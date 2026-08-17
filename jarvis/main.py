"""Entry loop: DLLs -> models -> listen/handle/speak."""
import os
import sys
import time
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

QUIT_WORDS = {"stop", "quit", "exit", "goodbye", "shut down", "shutdown",
              "go to sleep", "bye"}


def _norm(text: str) -> str:
    return text.lower().strip().rstrip(".!?,;")


def main() -> None:
    cfg = Config()
    print(f"[Jarvis] STT={cfg.STT_MODEL} ({cfg.STT_DEVICE}/{cfg.STT_COMPUTE}), "
          f"LLM={cfg.LLM_MODEL}")

    brain = Brain(cfg)

    # Debug mode: python run.py --text "open notepad"
    if "--text" in sys.argv:
        i = sys.argv.index("--text")
        command = " ".join(sys.argv[i + 1:]) or "open notepad"
        print(f"[Text mode] {command}")
        reply = brain.handle(command)
        if not reply:
            print("[Jarvis]: (no response)")
        else:
            print(f"[Jarvis]: {reply}")
        return

    try:
        stt = STT(cfg)
        if stt.model is None:
            print("[ERROR] Whisper model failed to load. Exiting.")
            sys.exit(1)
    except Exception as e:
        print(f"[ERROR] Could not initialize speech-to-text: {e}")
        sys.exit(1)

    voice = Speaker(cfg)  # falls back to text-only if TTS init fails
    voice.say("Jarvis online.")
    try:
        while True:
            text = listen(stt, cfg)
            if not text:
                continue
            print(f"[You]: {text}")
            if _norm(text) in QUIT_WORDS:
                voice.say("Shutting down.")
                break
            reply = brain.handle(text)
            if reply:
                voice.say(reply)
                time.sleep(0.3)  # let speakers settle so we don't transcribe ourselves
    except KeyboardInterrupt:
        print("\n[Jarvis] Ctrl+C, exiting.")


if __name__ == "__main__":
    main()
