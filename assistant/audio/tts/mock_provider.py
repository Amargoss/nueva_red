from assistant.audio.tts.base import TTSProvider


class MockTTS(TTSProvider):

    def synthesize(self, text: str) -> bytes:
        return f"audio({text})".encode()
