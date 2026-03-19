from __future__ import annotations
import os


class AudioConfig:
    """
    Configuración centralizada de audio.
    Permite cambiar proveedores vía variables de entorno.
    """

    @staticmethod
    def stt_provider() -> str:
        return os.getenv("AVI_STT_PROVIDER", "mock")

    @staticmethod
    def tts_provider() -> str:
        return os.getenv("AVI_TTS_PROVIDER", "mock")
