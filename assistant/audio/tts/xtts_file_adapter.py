from __future__ import annotations

import os
import tempfile


class XTTSFileAdapter:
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
                "Coqui TTS requiere PyTorch/Torchaudio instalados correctamente."
            ) from exc

        self._tts = TTS(self.model_name)

    def synthesize(self, text: str) -> bytes:
        if not text:
            return b""

        self._lazy_load()

        temp_path = None
        try:
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
                temp_path = f.name

            self._tts.tts_to_file(
                text=text,
                file_path=temp_path,
            )

            with open(temp_path, "rb") as f:
                return f.read()
        finally:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)
