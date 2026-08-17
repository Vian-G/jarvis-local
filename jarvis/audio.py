"""Mic stream + simple VAD: capture until ~1.2s of silence."""
import queue
import time

import numpy as np
import sounddevice as sd

from .config import Config

MIN_SPEECH_SEC = 0.35  # ignore coughs/clicks


def listen(stt, cfg: Config | None = None) -> str:
    cfg = cfg or Config()
    audio_q: queue.Queue = queue.Queue()

    def callback(indata, frames, time_info, status):  # noqa: ARG001
        audio_q.put(indata.copy())

    try:
        with sd.InputStream(samplerate=cfg.SAMPLE_RATE, channels=1,
                            dtype="int16", callback=callback):
            recording: list[np.ndarray] = []
            speaking = False
            silence_start = None
            print("[READY] Listening...")
            while True:
                try:
                    data = audio_q.get(timeout=1.0)
                except queue.Empty:
                    # keep polling so a disconnected device stays recoverable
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
