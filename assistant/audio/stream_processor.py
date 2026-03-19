from __future__ import annotations

from assistant.audio.models import AudioChunk
from assistant.audio.session_manager import AudioSessionManager
from assistant.audio.vad import SimpleVAD


class AudioStreamProcessor:
    """
    Procesa chunks de audio, los acumula por sesión y decide si deben enviarse a STT.
    """

    def __init__(self, session_manager: AudioSessionManager, vad: SimpleVAD):
        self.session_manager = session_manager
        self.vad = vad

    def process_chunk(self, chunk: AudioChunk) -> bool:
        self.session_manager.add_chunk(chunk)
        return self.vad.is_speech(chunk.data)

    def collect_session_audio(self, session_id: str) -> bytes:
        chunks = self.session_manager.get_chunks(session_id)
        return b"".join(chunk.data for chunk in chunks)

    def clear_session(self, session_id: str) -> None:
        self.session_manager.clear(session_id)
