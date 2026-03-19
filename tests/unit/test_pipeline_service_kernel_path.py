from assistant.cognitive_kernel.execution_engine import KernelExecutionEngine
from assistant.cognitive_kernel.kernel import CognitiveKernel
from assistant.cognitive_kernel.scheduler import KernelScheduler
from assistant.core.pipeline_service import PipelineService


class MockSTT:
    def transcribe(self, audio):
        return "enciende la luz"


class MockIntentDetector:
    def detect(self, text):
        return {"intent": "home_control", "entities": {}}


class MockPlanner:
    def plan(self, intent, entities):
        class _Plan:
            steps = ["detect_intent", "dispatch_home_action"]
            metadata = {}
        return _Plan()


class MockActionService:
    def handle_text(self, text, target_device_id):
        return {"success": True, "target_device_id": target_device_id}


class MockReflection:
    def review(self, text):
        return text


class MockTTS:
    def synthesize(self, text):
        return b"audio"


class EmptySupervisor:
    def process(self, text):
        return None


def test_pipeline_service_prefers_cognitive_kernel_when_available():
    scheduler = KernelScheduler(
        supervisor_kernel=EmptySupervisor(),
        intent_detector=MockIntentDetector(),
        planner=MockPlanner(),
    )
    execution_engine = KernelExecutionEngine(
        action_service=MockActionService(),
        reflection_engine=MockReflection(),
        tts_provider=MockTTS(),
    )
    kernel = CognitiveKernel(
        scheduler=scheduler,
        execution_engine=execution_engine,
    )

    pipeline = PipelineService(
        stt_provider=MockSTT(),
        intent_detector=MockIntentDetector(),
        planner=MockPlanner(),
        action_service=MockActionService(),
        reflection_engine=MockReflection(),
        tts_provider=MockTTS(),
        cognitive_kernel=kernel,
    )

    result = pipeline.handle_audio(b"audio", "light-kitchen-01")

    assert result["intent"] == "home_control"
    assert result["action_result"]["success"] is True
    assert result["source_mode"] == "planned"
