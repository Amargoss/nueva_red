from datetime import datetime, timezone

from assistant.audio.gateway import AudioGateway
from assistant.audio.models import AudioChunk
from assistant.audio.stt.mock_provider import MockSTT
from assistant.audio.tts.mock_provider import MockTTS


def test_audio_gateway_uses_stream_processor_end_to_end() -> None:
    gateway = AudioGateway(MockSTT(), MockTTS())

    chunk1 = AudioChunk(
        node_id="sim-mic",
        session_id="session-stream-1",
        sequence=0,
        data=b"\x00\x01abc",
        timestamp=datetime.now(timezone.utc),
    )

    response = gateway.receive_chunk(chunk1)

    assert response is not None
    assert b"AVI heard: simulated speech input" in response
