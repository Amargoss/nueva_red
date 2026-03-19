from assistant.home.command_dispatcher import HomeCommandDispatcher
from assistant.home.device_registry import DeviceRegistry
from assistant.home.home_action_service import HomeActionService
from assistant.home.home_skill_bridge import HomeSkillBridge
from assistant.home.models import DeviceState
from assistant.perception.mock_intent_provider import MockIntentDetector
from assistant.planning.mock_planner_provider import MockPlanner


def test_home_action_service_turns_on_device() -> None:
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

    service = HomeActionService(
        intent_detector=MockIntentDetector(),
        planner=MockPlanner(),
        home_skill_bridge=bridge,
    )

    result = service.handle_text("enciende la luz", "light-kitchen-01")

    assert result["success"] is True
    assert registry.get("light-kitchen-01").status == "on"
