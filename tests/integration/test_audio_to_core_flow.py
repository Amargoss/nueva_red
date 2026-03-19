from datetime import datetime, timezone

from assistant.audio.gateway import AudioGateway
from assistant.audio.models import AudioChunk
from assistant.audio.stt.mock_provider import MockSTT
from assistant.audio.tts.mock_provider import MockTTS


def test_audio_pipeline():

    gateway = AudioGateway(MockSTT(), MockTTS())

    chunk = AudioChunk(
        node_id="sim-mic",
        session_id="session1",
        sequence=0,
        data=b"hello",
        timestamp=datetime.now(timezone.utc),
    )

    response = gateway.receive_chunk(chunk)

    assert b"AVI heard" in response
