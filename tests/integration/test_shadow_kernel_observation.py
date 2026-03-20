from assistant.cognitive_kernel.execution_engine import KernelExecutionEngine
from assistant.cognitive_kernel.kernel import CognitiveKernel
from assistant.cognitive_kernel.scheduler import KernelScheduler
from assistant.cognitive_kernel.shadow_kernel import ShadowCognitiveKernel
from assistant.core.pipeline_service import PipelineService
from assistant.learning.experience_store import ExperienceStore
from assistant.perception.mock_intent_provider import MockIntentDetector
from assistant.planning.mock_planner_provider import MockPlanner
from assistant.telemetry.evolution_log import EvolutionLog
from assistant.telemetry.observation_logger import ObservationLogger


class MockSTT:
    def transcribe(self, audio):
        return "enciende la luz"


class MockTTS:
    def synthesize(self, text):
        return b"audio-bytes"


class MockActionService:
    def handle_text(self, text, target_device_id):
        return {"success": True, "action": "turn_on", "target_device_id": target_device_id}


class MockReflectionEngine:
    def review(self, response_text):
        return response_text


def test_shadow_kernel_observes_without_breaking_pipeline():
    evolution_log = EvolutionLog()
    observation_logger = ObservationLogger(evolution_log=evolution_log)
    shadow_kernel = ShadowCognitiveKernel(observation_logger=observation_logger)
    experience_store = ExperienceStore()

    kernel = CognitiveKernel(
        scheduler=KernelScheduler(
            supervisor_kernel=None,
            intent_detector=MockIntentDetector(),
            planner=MockPlanner(),
        ),
        execution_engine=KernelExecutionEngine(
            action_service=MockActionService(),
            reflection_engine=MockReflectionEngine(),
            tts_provider=MockTTS(),
        ),
        shadow_kernel=shadow_kernel,
        experience_store=experience_store,
    )

    pipeline = PipelineService(
        stt_provider=MockSTT(),
        intent_detector=None,
        planner=None,
        action_service=None,
        reflection_engine=None,
        tts_provider=MockTTS(),
        shadow_kernel=shadow_kernel,
        experience_store=experience_store,
        cognitive_kernel=kernel,
    )

    result = pipeline.handle_audio(b"audio", "light-kitchen-01")

    assert result["response_text"] is not None
    assert len(observation_logger.all()) == 2
    assert experience_store.latest_record() is not None
    assert experience_store.latest_record().target_device_id == "light-kitchen-01"
