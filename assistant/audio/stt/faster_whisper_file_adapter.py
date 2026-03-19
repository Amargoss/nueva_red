from __future__ import annotations

import os
import tempfile


class FasterWhisperFileAdapter:
    def __init__(self, model_size: str = "base", device: str = "auto"):
        self.model_size = model_size
        self.device = device
        self._model = None

    def _lazy_load(self) -> None:
        if self._model is not None:
            return

        from faster_whisper import WhisperModel
        self._model = WhisperModel(self.model_size, device=self.device)

    def transcribe(self, audio_bytes: bytes) -> str:
        if not audio_bytes:
            return ""

        self._lazy_load()

        temp_path = None
        try:
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
                f.write(audio_bytes)
                temp_path = f.name

            segments, info = self._model.transcribe(temp_path)
            text = "".join(segment.text for segment in segments).strip()
            return text
        finally:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)
