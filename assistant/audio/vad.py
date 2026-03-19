from __future__ import annotations


class SimpleVAD:
    """
    VAD simple para Sprint 6.
    Detecta si un chunk contiene audio no vacío y no solo silencio nulo.
    Más adelante puede reemplazarse por webrtcvad.
    """

    def __init__(self, silence_bytes: bytes = b"\x00"):
        self.silence_bytes = silence_bytes

    def is_speech(self, audio_bytes: bytes) -> bool:
        if not audio_bytes:
            return False
        return any(byte != 0 for byte in audio_bytes)
