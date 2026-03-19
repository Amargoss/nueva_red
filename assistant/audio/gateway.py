from __future__ import annotations

from assistant.audio.models import AudioChunk
from assistant.audio.session_manager import AudioSessionManager
from assistant.audio.stt.base import STTProvider
from assistant.audio.tts.base import TTSProvider
from assistant.audio.stream_processor import AudioStreamProcessor
from assistant.audio.vad import SimpleVAD


class AudioGateway:
    def __init__(
        self,
        stt: STTProvider,
        tts: TTSProvider,
        session_manager: AudioSessionManager | None = None,
        vad: SimpleVAD | None = None,
    ):
        self.session_manager = session_manager or AudioSessionManager()
        self.vad = vad or SimpleVAD()
        self.stream_processor = AudioStreamProcessor(self.session_manager, self.vad)
        self.stt = stt
        self.tts = tts

    def receive_chunk(self, chunk: AudioChunk) -> bytes | None:
        has_speech = self.stream_processor.process_chunk(chunk)

        if not has_speech:
            return None

        audio_bytes = self.stream_processor.collect_session_audio(chunk.session_id)
        transcript = self.stt.transcribe(audio_bytes)
        response_text = self.generate_response(transcript)
        response_audio = self.tts.synthesize(response_text)

        self.stream_processor.clear_session(chunk.session_id)
        return response_audio

    def generate_response(self, text: str) -> str:
        return f"AVI heard: {text}"
