from __future__ import annotations

from assistant.home.device_registry import DeviceRegistry


class HomeCommandDispatcher:
    def __init__(self, device_registry: DeviceRegistry) -> None:
        self.device_registry = device_registry

    def dispatch(self, device_id: str, command: str) -> bool:
        if command == "turn_on":
            return self.device_registry.update_status(device_id, "on")

        if command == "turn_off":
            return self.device_registry.update_status(device_id, "off")

        return False
