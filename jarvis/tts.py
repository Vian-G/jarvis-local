"""Spoken responses. Swap pyttsx3 for Piper if you want nicer voices."""
import pyttsx3

from .config import Config


class Speaker:
    def __init__(self, cfg: Config | None = None) -> None:
        cfg = cfg or Config()
        try:
            self.engine = pyttsx3.init()
            self.engine.setProperty("rate", cfg.TTS_RATE)
        except Exception as e:  # no audio output device, driver issue, etc.
            print(f"[WARN] TTS unavailable ({e}); falling back to text only.")
            self.engine = None

    def say(self, text: str) -> None:
        print(f"[Jarvis]: {text}")
        if self.engine is None:
            return
        try:
            self.engine.say(text)
            self.engine.runAndWait()
        except Exception as e:  # a TTS hiccup must not kill the main loop
            print(f"[WARN] TTS playback failed: {e}")
