from assistant.cognitive_kernel.execution_engine import KernelExecutionEngine
from assistant.cognitive_kernel.kernel import CognitiveKernel
from assistant.cognitive_kernel.scheduler import KernelScheduler
from assistant.cognitive_kernel.shadow_kernel import ShadowCognitiveKernel
from assistant.learning.experience_store import ExperienceStore
from assistant.telemetry.evolution_log import EvolutionLog
from assistant.telemetry.observation_logger import ObservationLogger


class MockIntentDetector:
    def detect(self, text):
        return {"intent": "home_control", "entities": {"raw_text": text}}


class MockPlanner:
    def plan(self, intent, entities):
        class _Plan:
            steps = ["detect_intent", "dispatch_home_action"]
            metadata = {}
        return _Plan()


class MockSupervisor:
    def process(self, text):
        return None


class MockActionService:
    def handle_text(self, text, target_device_id):
        return {"success": True, "used_tools": ["home_action"], "target_device_id": target_device_id}


class MockReflection:
    def review(self, text):
        return text


class MockTTS:
    def synthesize(self, text):
        return b"ok"


def test_cognitive_kernel_processes_text_and_persists_observation():
    evolution_log = EvolutionLog()
    observation_logger = ObservationLogger(evolution_log=evolution_log)
    shadow_kernel = ShadowCognitiveKernel(observation_logger=observation_logger)
    experience_store = ExperienceStore()

    scheduler = KernelScheduler(
        supervisor_kernel=MockSupervisor(),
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
        shadow_kernel=shadow_kernel,
        experience_store=experience_store,
    )

    result = kernel.process_text(
        text="enciende la luz",
        target_device_id="light-kitchen-01",
    )

    assert result["intent"] == "home_control"
    assert result["action_result"]["success"] is True
    assert len(observation_logger.all()) == 1
    assert experience_store.latest_record() is not None
