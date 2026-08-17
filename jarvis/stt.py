"""GPU/CPU speech-to-text via faster-whisper (CTranslate2)."""
from faster_whisper import WhisperModel

from .config import Config


class STT:
    def __init__(self, cfg: Config | None = None) -> None:
        cfg = cfg or Config()
        self.model = None
        try:
            self.model = WhisperModel(cfg.STT_MODEL, device=cfg.STT_DEVICE,
                                      compute_type=cfg.STT_COMPUTE)
        except Exception as e:  # model not downloaded, CUDA unavailable, etc.
            print(f"[ERROR] Could not load Whisper model: {e}")

    def transcribe(self, audio) -> str:
        if self.model is None:
            return ""
        try:
            segments, _ = self.model.transcribe(
                audio,
                language="en",
                beam_size=1,
                vad_filter=True,
                vad_parameters={"min_silence_duration_ms": 400},
            )
            return " ".join(s.text for s in segments).strip()
        except Exception as e:  # noqa: BLE001
            print(f"[ERROR] Transcription failed: {e}")
            return ""
