from assistant.core.pipeline_service import PipelineService


class MockSTT:
    def transcribe(self, audio):
        return "hola desde audio"


class MockIntentDetector:
    def detect(self, text):
        return {"intent": "conversation", "entities": {}}


class MockPlanner:
    def plan(self, intent, entities):
        class _Plan:
            steps = ["respond"]
        return _Plan()


class MockActionService:
    def handle_text(self, text, target_device_id):
        return {"success": True}


class MockReflectionEngine:
    def review(self, response_text):
        return response_text


class MockTTS:
    def synthesize(self, text):
        return b"audio-bytes"


class MockCognitiveKernel:
    def process_text(self, *, text, target_device_id=None):
        return {
            "text": text,
            "route": "conversation",
            "intent": "conversation",
            "response_text": "respuesta desde kernel",
            "source_mode": "planned",
            "target_device_id": target_device_id,
        }


def test_pipeline_service_uses_cognitive_kernel_when_configured():
    pipeline = PipelineService(
        stt_provider=MockSTT(),
        intent_detector=MockIntentDetector(),
        planner=MockPlanner(),
        action_service=MockActionService(),
        reflection_engine=MockReflectionEngine(),
        tts_provider=MockTTS(),
        cognitive_kernel=MockCognitiveKernel(),
    )

    result = pipeline.handle_audio(b"audio", "node-1")

    assert result["intent"] == "conversation"
    assert result["response_text"] == "respuesta desde kernel"
    assert result["target_device_id"] == "node-1"
