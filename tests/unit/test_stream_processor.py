from datetime import datetime, timezone

from assistant.audio.models import AudioChunk
from assistant.audio.session_manager import AudioSessionManager
from assistant.audio.stream_processor import AudioStreamProcessor
from assistant.audio.vad import SimpleVAD


def test_stream_processor_collects_audio() -> None:
    manager = AudioSessionManager()
    processor = AudioStreamProcessor(manager, SimpleVAD())

    chunk1 = AudioChunk(
        node_id="mic1",
        session_id="s1",
        sequence=0,
        data=b"abc",
        timestamp=datetime.now(timezone.utc),
    )
    chunk2 = AudioChunk(
        node_id="mic1",
        session_id="s1",
        sequence=1,
        data=b"def",
        timestamp=datetime.now(timezone.utc),
    )

    processor.process_chunk(chunk1)
    processor.process_chunk(chunk2)

    assert processor.collect_session_audio("s1") == b"abcdef"


def test_stream_processor_can_clear_session() -> None:
    manager = AudioSessionManager()
    processor = AudioStreamProcessor(manager, SimpleVAD())

    chunk = AudioChunk(
        node_id="mic1",
        session_id="s1",
        sequence=0,
        data=b"abc",
        timestamp=datetime.now(timezone.utc),
    )

    processor.process_chunk(chunk)
    processor.clear_session("s1")

    assert processor.collect_session_audio("s1") == b""
