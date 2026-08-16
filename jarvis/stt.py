"""GPU/CPU speech-to-text via faster-whisper (CTranslate2)."""
from faster_whisper import WhisperModel

from .config import Config


class STT:
    def __init__(self, cfg: Config | None = None) -> None:
        cfg = cfg or Config()
        self.model = WhisperModel(cfg.STT_MODEL, device=cfg.STT_DEVICE,
                                  compute_type=cfg.STT_COMPUTE)

    def transcribe(self, audio) -> str:
        segments, _ = self.model.transcribe(
            audio,
            language="en",
            beam_size=1,
            vad_filter=True,
            vad_parameters={"min_silence_duration_ms": 400},
        )
        return " ".join(s.text for s in segments).strip()
