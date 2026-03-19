from __future__ import annotations

from assistant.audio.stt.base import STTProvider


class FasterWhisperSTT(STTProvider):
    """
    Wrapper seguro para Faster-Whisper.
    En Sprint 6 no exige dependencia instalada para permitir tests limpios.
    """

    def __init__(self, model_name: str = "small", device: str = "auto"):
        self.model_name = model_name
        self.device = device
        self._model = None

    def _lazy_load(self) -> None:
        if self._model is not None:
            return

        try:
            from faster_whisper import WhisperModel
        except ImportError as exc:
            raise RuntimeError(
                "faster-whisper no está instalado. Instálalo para usar FasterWhisperSTT."
            ) from exc

        self._model = WhisperModel(self.model_name, device=self.device)

    def transcribe(self, audio_bytes: bytes) -> str:
        if not audio_bytes:
            return ""

        # Sprint 6: dejamos carga diferida, pero no implementamos archivo temporal todavía.
        # Así preservamos estabilidad del proyecto.
        self._lazy_load()
        return "[faster-whisper transcription pending stream/file adapter]"
