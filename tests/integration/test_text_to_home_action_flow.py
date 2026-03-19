from assistant.home.command_dispatcher import HomeCommandDispatcher
from assistant.home.device_registry import DeviceRegistry
from assistant.home.home_action_service import HomeActionService
from assistant.home.home_skill_bridge import HomeSkillBridge
from assistant.home.models import DeviceState
from assistant.perception.mock_intent_provider import MockIntentDetector
from assistant.planning.mock_planner_provider import MockPlanner


def test_text_to_home_action_flow() -> None:
    registry = DeviceRegistry()
    registry.register(
        DeviceState(
            device_id="light-living-01",
            room_id="living_room",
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

    result = service.handle_text("enciende la luz del living", "light-living-01")

    assert result["success"] is True
    assert registry.get("light-living-01").status == "on"
