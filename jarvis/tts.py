"""Spoken responses. Swap pyttsx3 for Piper if you want nicer voices."""
import pyttsx3

from .config import Config


class Speaker:
    def __init__(self, cfg: Config | None = None) -> None:
        cfg = cfg or Config()
        self.engine = pyttsx3.init()
        self.engine.setProperty("rate", cfg.TTS_RATE)

    def say(self, text: str) -> None:
        print(f"[Jarvis]: {text}")
        self.engine.say(text)
        self.engine.runAndWait()
