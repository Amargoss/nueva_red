from assistant.audio.gateway import AudioGateway
from assistant.audio.stt.mock_provider import MockSTT
from assistant.audio.tts.mock_provider import MockTTS
from assistant.core.dialogue_manager import DialogueManager
from assistant.core.turn_manager import TurnManager
from assistant.memory.conversation_memory import ConversationMemory
from assistant.runtime.conversation_runtime import ConversationRuntime


class FakeMicrophoneStream:
    def __init__(self, payload: bytes = b"RIFFfakewavdata"):
        self.payload = payload

    def listen_once(self) -> bytes:
        return self.payload


class FakePipeline:
    def handle_text(self, text: str, *, target_device_id: str | None = None) -> dict:
        return {
            "text": text,
            "intent": "conversation",
            "plan": ["respond"],
            "action_result": None,
            "response_text": "hola, ¿en qué puedo ayudarte?",
        }


class EmptyTranscriptSTT(MockSTT):
    def transcribe(self, audio_bytes: bytes) -> str:
        return ""


def build_runtime(*, mic_payload: bytes = b"RIFFfakewavdata", stt=None, tts=None) -> ConversationRuntime:
    pipeline = FakePipeline()
    gateway = AudioGateway(stt or MockSTT(), tts or MockTTS(), pipeline=pipeline)
    return ConversationRuntime(
        microphone_stream=FakeMicrophoneStream(mic_payload),
        pipeline=pipeline,
        dialogue_manager=DialogueManager(ConversationMemory()),
        turn_manager=TurnManager(),
        audio_gateway=gateway,
    )


def test_conversation_runtime_runs_once() -> None:
    runtime = build_runtime()

    result = runtime.run_once()

    assert result["text"] == "simulated speech input"
    assert result["response_text"] == "hola, ¿en qué puedo ayudarte?"
    assert result["state"] == "responding"


def test_conversation_runtime_returns_none_when_no_audio() -> None:
    runtime = build_runtime(mic_payload=b"")

    result = runtime.run_once()

    assert result is None


def test_conversation_runtime_returns_none_when_transcript_is_empty() -> None:
    runtime = build_runtime(stt=EmptyTranscriptSTT())

    result = runtime.run_once()

    assert result is None


def test_conversation_runtime_close_session() -> None:
    runtime = build_runtime()

    payload = runtime.close()

    assert payload["state"] == "closed"
    assert "session_closed" in payload["history"]


def test_conversation_runtime_follow_up_valid() -> None:
    runtime = build_runtime()

    first = runtime.run_once()
    second = runtime.run_once()

    assert first["session_id"] == second["session_id"]
    assert second["continue_session"] is True
