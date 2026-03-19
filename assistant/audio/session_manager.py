from __future__ import annotations
from collections import defaultdict
from assistant.audio.models import AudioChunk


class AudioSessionManager:

    def __init__(self):
        self.sessions: dict[str, list[AudioChunk]] = defaultdict(list)

    def add_chunk(self, chunk: AudioChunk):
        self.sessions[chunk.session_id].append(chunk)

    def get_chunks(self, session_id: str):
        return self.sessions.get(session_id, [])

    def clear(self, session_id: str):
        if session_id in self.sessions:
            del self.sessions[session_id]
