from datetime import datetime, timezone

from assistant.audio.gateway import AudioGateway
from assistant.audio.models import AudioChunk
from assistant.audio.stt.mock_provider import MockSTT
from assistant.audio.tts.mock_provider import MockTTS
from assistant.audio.vad import SimpleVAD


def test_audio_gateway_roundtrip_with_speech() -> None:
    gateway = AudioGateway(MockSTT(), MockTTS(), vad=SimpleVAD())

    chunk = AudioChunk(
        node_id="sim-mic",
        session_id="session1",
        sequence=0,
        data=b"\x01hello",
        timestamp=datetime.now(timezone.utc),
    )

    response = gateway.receive_chunk(chunk)

    assert response is not None
    assert b"AVI heard" in response


def test_audio_gateway_ignores_silence() -> None:
    gateway = AudioGateway(MockSTT(), MockTTS(), vad=SimpleVAD())

    chunk = AudioChunk(
        node_id="sim-mic",
        session_id="session2",
        sequence=0,
        data=b"\x00\x00\x00",
        timestamp=datetime.now(timezone.utc),
    )

    response = gateway.receive_chunk(chunk)

    assert response is None
