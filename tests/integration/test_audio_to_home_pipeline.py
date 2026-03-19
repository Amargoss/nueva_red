from assistant.core.pipeline_service import PipelineService
from assistant.home.command_dispatcher import HomeCommandDispatcher
from assistant.home.device_registry import DeviceRegistry
from assistant.home.home_action_service import HomeActionService
from assistant.home.home_skill_bridge import HomeSkillBridge
from assistant.home.models import DeviceState
from assistant.perception.mock_intent_provider import MockIntentDetector
from assistant.planning.mock_planner_provider import MockPlanner
from assistant.reflection.mock_reflection_provider import MockReflectionEngine


class MockSTT:
    def transcribe(self, audio):
        return "enciende la luz"


class MockTTS:
    def synthesize(self, text):
        return b"audio"


def test_audio_pipeline_updates_device():
    registry = DeviceRegistry()

    registry.register(
        DeviceState(
            device_id="light-kitchen-01",
            room_id="kitchen",
            device_type="light",
        )
    )

    dispatcher = HomeCommandDispatcher(registry)
    bridge = HomeSkillBridge(dispatcher)

    action_service = HomeActionService(
        intent_detector=MockIntentDetector(),
        planner=MockPlanner(),
        home_skill_bridge=bridge,
    )

    pipeline = PipelineService(
        stt_provider=MockSTT(),
        intent_detector=MockIntentDetector(),
        planner=MockPlanner(),
        action_service=action_service,
        reflection_engine=MockReflectionEngine(),
        tts_provider=MockTTS(),
    )

    pipeline.handle_audio(b"audio", "light-kitchen-01")

    assert registry.get("light-kitchen-01").status == "on"
