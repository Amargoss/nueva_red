from assistant.home.device_registry import DeviceRegistry
from assistant.home.models import DeviceState


def test_device_registry_register_and_get() -> None:
    registry = DeviceRegistry()

    device = DeviceState(
        device_id="light-kitchen-01",
        room_id="kitchen",
        device_type="light",
    )

    registry.register(device)

    assert registry.get("light-kitchen-01") is not None
    assert registry.get("light-kitchen-01").room_id == "kitchen"


def test_device_registry_update_status() -> None:
    registry = DeviceRegistry()

    registry.register(
        DeviceState(
            device_id="light-kitchen-01",
            room_id="kitchen",
            device_type="light",
        )
    )

    changed = registry.update_status("light-kitchen-01", "on")

    assert changed is True
    assert registry.get("light-kitchen-01").status == "on"
