"""Wake word + mic VAD: wait for Hey Jarvis, then capture one command."""
import queue
import sys
import time

import numpy as np
import sounddevice as sd

from .config import Config

MIN_SPEECH_SEC = 0.35  # ignore coughs/clicks
_WAKE_MODEL = "hey_jarvis"


def _play_wake_sound() -> None:
    """Play a short notification sound without adding an audio dependency."""
    if sys.platform == "win32":
        try:
            import winsound
            winsound.MessageBeep(winsound.MB_OK)
        except Exception as e:  # noqa: BLE001
            print(f"[WARN] Could not play wake sound: {e}")


def wait_for_wake_word(cfg: Config | None = None) -> bool:
    """Block until openWakeWord detects the built-in phrase 'Hey Jarvis'."""
    cfg = cfg or Config()
    try:
        from openwakeword.model import Model
        model = Model(wakeword_models=[_WAKE_MODEL])
    except Exception as e:  # package/model unavailable
        print(f"[ERROR] Wake word unavailable: {e}")
        return False

    audio_q: queue.Queue = queue.Queue()

    def callback(indata, frames, time_info, status):  # noqa: ARG001
        if status:
            print(f"[WARN] Microphone status: {status}")
        audio_q.put(indata.copy().flatten())

    try:
        with sd.InputStream(samplerate=cfg.SAMPLE_RATE, channels=1,
                            dtype="int16", blocksize=1280, callback=callback):
            print("[READY] Say 'Hey Jarvis' to begin.")
            while True:
                try:
                    audio = audio_q.get(timeout=1.0)
                except queue.Empty:
                    continue
                scores = model.predict(audio)
                score = scores.get(_WAKE_MODEL, 0.0)
                if score >= cfg.WAKE_WORD_THRESHOLD:
                    print(f"[WAKE] Hey Jarvis detected ({score:.2f})")
                    _play_wake_sound()
                    return True
    except Exception as e:  # noqa: BLE001
        print(f"[ERROR] Microphone unavailable: {e}")
        return False


def listen(stt, cfg: Config | None = None) -> str:
    """Capture speech after activation until ~1.2 seconds of silence."""
    cfg = cfg or Config()
    audio_q: queue.Queue = queue.Queue()

    def callback(indata, frames, time_info, status):  # noqa: ARG001
        if status:
            print(f"[WARN] Microphone status: {status}")
        audio_q.put(indata.copy())

    try:
        with sd.InputStream(samplerate=cfg.SAMPLE_RATE, channels=1,
                            dtype="int16", callback=callback):
            recording: list[np.ndarray] = []
            speaking = False
            silence_start = None
            print("[READY] Listening for command...")
            while True:
                try:
                    data = audio_q.get(timeout=1.0)
                except queue.Empty:
                    continue
                amp = np.abs(data).mean()
                if amp > cfg.SILENCE_THRESHOLD:
                    if not speaking:
                        print("[REC] Voice detected")
                        speaking = True
                    recording.append(data)
                    silence_start = None
                elif speaking:
                    recording.append(data)
                    if silence_start is None:
                        silence_start = time.time()
                    elif time.time() - silence_start > cfg.SILENCE_DURATION:
                        audio = (np.concatenate(recording, axis=0).flatten()
                                 .astype(np.float32) / 32768.0)
                        if len(audio) < cfg.SAMPLE_RATE * MIN_SPEECH_SEC:
                            print("[STT] Too short, ignoring.")
                            recording, speaking, silence_start = [], False, None
                            continue
                        print("[STT] Transcribing...")
                        return stt.transcribe(audio)
    except Exception as e:  # noqa: BLE001
        print(f"[ERROR] Microphone unavailable: {e}")
        return ""
