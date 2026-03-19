from assistant.home.command_dispatcher import HomeCommandDispatcher
from assistant.home.device_registry import DeviceRegistry
from assistant.home.home_skill_bridge import HomeSkillBridge
from assistant.home.models import DeviceState


def test_home_skill_bridge_executes_turn_on() -> None:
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

    result = bridge.execute("turn_on", "light-kitchen-01")

    assert result["success"] is True
    assert registry.get("light-kitchen-01").status == "on"
