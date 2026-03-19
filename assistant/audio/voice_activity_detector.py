from __future__ import annotations

from assistant.audio.vad import SimpleVAD


class VoiceActivityDetector:
    def __init__(self) -> None:
        self.vad = SimpleVAD()

    def has_speech(self, audio_bytes: bytes) -> bool:
        return self.vad.is_speech(audio_bytes)
