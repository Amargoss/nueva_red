from __future__ import annotations

from assistant.audio.tts.base import TTSProvider


class XTTSProvider(TTSProvider):
    """
    Wrapper seguro para XTTS.
    En Sprint 6 no exige dependencia instalada para permitir tests limpios.
    """

    def __init__(self, model_name: str = "tts_models/multilingual/multi-dataset/xtts_v2"):
        self.model_name = model_name
        self._tts = None

    def _lazy_load(self) -> None:
        if self._tts is not None:
            return

        try:
            from TTS.api import TTS
        except ImportError as exc:
            raise RuntimeError(
                "Coqui TTS no está instalado. Instálalo para usar XTTSProvider."
            ) from exc

        self._tts = TTS(self.model_name)

    def synthesize(self, text: str) -> bytes:
        if not text:
            return b""

        self._lazy_load()
        return f"[xtts audio pending wav generation for: {text}]".encode()
