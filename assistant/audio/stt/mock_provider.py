from assistant.audio.stt.base import STTProvider


class MockSTT(STTProvider):

    def transcribe(self, audio_bytes: bytes) -> str:
        return "simulated speech input"
