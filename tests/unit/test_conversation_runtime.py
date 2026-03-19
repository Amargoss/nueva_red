from assistant.core.dialogue_manager import DialogueManager
from assistant.core.turn_manager import TurnManager
from assistant.memory.conversation_memory import ConversationMemory
from assistant.runtime.conversation_runtime import ConversationRuntime


class FakeMicrophoneStream:
    def listen_once(self) -> bytes:
        return b"RIFFfakewavdata"


class FakeSilentMicrophoneStream:
    def listen_once(self):
        return None


class FakePipeline:
    def handle_audio(self, audio_bytes: bytes, target_device_id: str) -> dict:
        return {
            "text": "hola avi",
            "intent": "conversation",
            "plan": ["respond"],
            "action_result": None,
            "response_text": "hola, ¿en qué puedo ayudarte?",
            "audio_response": b"audio",
        }


class FakeEmptyTranscriptPipeline:
    def handle_audio(self, audio_bytes: bytes, target_device_id: str) -> dict:
        return {
            "text": "",
            "intent": "conversation",
            "plan": ["respond"],
            "action_result": None,
            "response_text": "hola",
            "audio_response": b"audio",
        }


def test_conversation_runtime_runs_once() -> None:
    runtime = ConversationRuntime(
        microphone_stream=FakeMicrophoneStream(),
        pipeline=FakePipeline(),
        dialogue_manager=DialogueManager(ConversationMemory()),
        turn_manager=TurnManager(),
    )

    result = runtime.run_once()

    assert result["text"] == "hola avi"
    assert result["response_text"] == "hola, ¿en qué puedo ayudarte?"


def test_conversation_runtime_returns_none_when_no_audio() -> None:
    runtime = ConversationRuntime(
        microphone_stream=FakeSilentMicrophoneStream(),
        pipeline=FakePipeline(),
        dialogue_manager=DialogueManager(ConversationMemory()),
        turn_manager=TurnManager(),
    )

    result = runtime.run_once()

    assert result is None


def test_conversation_runtime_returns_none_when_transcript_is_empty() -> None:
    runtime = ConversationRuntime(
        microphone_stream=FakeMicrophoneStream(),
        pipeline=FakeEmptyTranscriptPipeline(),
        dialogue_manager=DialogueManager(ConversationMemory()),
        turn_manager=TurnManager(),
    )

    result = runtime.run_once()

    assert result is None
