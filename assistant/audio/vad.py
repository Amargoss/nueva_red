from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True, frozen=True)
class VADAnalysis:
    is_speech: bool
    is_empty: bool
    is_silence: bool


class SimpleVAD:
    """
    VAD simple para Sprint 5.
    Detecta audio vacío, silencio repetido y presencia básica de voz.
    """

    def __init__(self, silence_bytes: bytes = b"\x00", repeated_silence_limit: int = 2):
        self.silence_bytes = silence_bytes
        self.repeated_silence_limit = repeated_silence_limit

    def analyze(self, audio_bytes: bytes) -> VADAnalysis:
        if not audio_bytes:
            return VADAnalysis(is_speech=False, is_empty=True, is_silence=True)
        is_speech = any(byte != 0 for byte in audio_bytes)
        return VADAnalysis(is_speech=is_speech, is_empty=False, is_silence=not is_speech)

    def is_speech(self, audio_bytes: bytes) -> bool:
        return self.analyze(audio_bytes).is_speech
