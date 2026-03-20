from datetime import datetime, timezone

from assistant.audio.gateway import AudioGateway
from assistant.audio.models import AudioChunk
from assistant.audio.stt.mock_provider import MockSTT
from assistant.audio.tts.mock_provider import MockTTS
from assistant.audio.vad import SimpleVAD


class EmptyTranscriptSTT(MockSTT):
    def transcribe(self, audio_bytes: bytes) -> str:
        return "   "


class ExplodingSTT(MockSTT):
    def transcribe(self, audio_bytes: bytes) -> str:
        raise RuntimeError("stt down")


class ExplodingTTS(MockTTS):
    def synthesize(self, text: str) -> bytes:
        raise RuntimeError("tts down")


class FakePipeline:
    def handle_text(self, text: str, *, target_device_id: str | None = None) -> dict:
        return {
            "text": text,
            "response_text": f"respuesta para {text}",
            "intent": "supervisor",
            "plan": ["respond"],
            "action_result": None,
        }


def test_audio_gateway_roundtrip_with_speech() -> None:
    gateway = AudioGateway(MockSTT(), MockTTS(), pipeline=FakePipeline(), vad=SimpleVAD())

    chunk = AudioChunk(
        node_id="sim-mic",
        session_id="session1",
        sequence=0,
        data=b"\x01hello",
        timestamp=datetime.now(timezone.utc),
    )

    response = gateway.receive_chunk(chunk)

    assert response is not None
    assert b"respuesta para" in response


def test_audio_gateway_ignores_silence() -> None:
    gateway = AudioGateway(MockSTT(), MockTTS(), pipeline=FakePipeline(), vad=SimpleVAD())

    chunk = AudioChunk(
        node_id="sim-mic",
        session_id="session2",
        sequence=0,
        data=b"\x00\x00\x00",
        timestamp=datetime.now(timezone.utc),
    )

    response = gateway.receive_chunk(chunk)

    assert response is None


def test_audio_gateway_returns_empty_audio_error() -> None:
    gateway = AudioGateway(MockSTT(), MockTTS(), pipeline=FakePipeline())

    result = gateway.process_turn(
        request=__import__("assistant.audio.contracts", fromlist=["VoiceTurnRequest"]).VoiceTurnRequest(
            session_id="audio-empty",
            audio_bytes=b"",
        )
    )

    assert result.error_code == "empty_audio"
    assert result.state == "recovering"


def test_audio_gateway_recovers_from_empty_transcript() -> None:
    gateway = AudioGateway(EmptyTranscriptSTT(), MockTTS(), pipeline=FakePipeline())
    request_cls = __import__("assistant.audio.contracts", fromlist=["VoiceTurnRequest"]).VoiceTurnRequest

    result = gateway.process_turn(request_cls(session_id="empty-transcript", audio_bytes=b"\x01voice"))

    assert result.error_code == "empty_transcript"
    assert result.continue_session is True


def test_audio_gateway_recovers_from_stt_failure() -> None:
    gateway = AudioGateway(ExplodingSTT(), MockTTS(), pipeline=FakePipeline())
    request_cls = __import__("assistant.audio.contracts", fromlist=["VoiceTurnRequest"]).VoiceTurnRequest

    result = gateway.process_turn(request_cls(session_id="stt-fail", audio_bytes=b"\x01voice"))

    assert result.error_code == "stt_failed"
    assert result.state == "recovering"


def test_audio_gateway_recovers_from_tts_failure() -> None:
    gateway = AudioGateway(MockSTT(), ExplodingTTS(), pipeline=FakePipeline())
    request_cls = __import__("assistant.audio.contracts", fromlist=["VoiceTurnRequest"]).VoiceTurnRequest

    result = gateway.process_turn(request_cls(session_id="tts-fail", audio_bytes=b"\x01voice"))

    assert result.error_code == "tts_failed"
    assert result.response_text == "respuesta para simulated speech input"


def test_audio_gateway_detects_repeated_silence() -> None:
    gateway = AudioGateway(MockSTT(), MockTTS(), pipeline=FakePipeline(), vad=SimpleVAD(repeated_silence_limit=2))

    silent_chunk = AudioChunk(
        node_id="sim-mic",
        session_id="session3",
        sequence=0,
        data=b"\x00\x00",
        timestamp=datetime.now(timezone.utc),
    )
    gateway.receive_chunk(silent_chunk)
    gateway.receive_chunk(silent_chunk)

    state = gateway.get_session_state("session3")

    assert state.stage.value == "recovering"
    assert state.last_error == "repeated_silence"


def test_audio_gateway_closes_session() -> None:
    gateway = AudioGateway(MockSTT(), MockTTS(), pipeline=FakePipeline())

    state = gateway.close_session("session-close")

    assert state.stage.value == "closed"
