from assistant.core.pipeline_service import PipelineService
from assistant.perception.mock_intent_provider import MockIntentDetector
from assistant.planning.mock_planner_provider import MockPlanner
from assistant.reflection.mock_reflection_provider import MockReflectionEngine


class MockSTT:
    def transcribe(self, audio):
        return "enciende la luz"


class MockTTS:
    def synthesize(self, text):
        return b"audio-bytes"


class MockActionService:
    def handle_text(self, text, target_device_id):
        return {"success": True}


def test_pipeline_service_runs_full_flow():
    pipeline = PipelineService(
        stt_provider=MockSTT(),
        intent_detector=MockIntentDetector(),
        planner=MockPlanner(),
        action_service=MockActionService(),
        reflection_engine=MockReflectionEngine(),
        tts_provider=MockTTS(),
    )

    result = pipeline.handle_audio(b"audio", "light-kitchen-01")

    assert result["intent"] is not None
    assert result["response_text"] is not None


def test_pipeline_service_conversation_does_not_force_action_failure():
    class ConversationSTT:
        def transcribe(self, audio):
            return "hola avi"

    pipeline = PipelineService(
        stt_provider=ConversationSTT(),
        intent_detector=MockIntentDetector(),
        planner=MockPlanner(),
        action_service=MockActionService(),
        reflection_engine=MockReflectionEngine(),
        tts_provider=MockTTS(),
    )

    result = pipeline.handle_audio(b"audio", "light-kitchen-01")

    assert "Te escuché decir" in result["response_text"]
