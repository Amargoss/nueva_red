from __future__ import annotations

from threading import RLock

from assistant.home.models import DeviceState


class DeviceRegistry:
    def __init__(self) -> None:
        self._devices: dict[str, DeviceState] = {}
        self._lock = RLock()

    def register(self, device: DeviceState) -> DeviceState:
        with self._lock:
            self._devices[device.device_id] = device
            return device

    def get(self, device_id: str) -> DeviceState | None:
        with self._lock:
            return self._devices.get(device_id)

    def all(self) -> list[DeviceState]:
        with self._lock:
            return list(self._devices.values())

    def by_room(self, room_id: str) -> list[DeviceState]:
        with self._lock:
            return [device for device in self._devices.values() if device.room_id == room_id]

    def update_status(self, device_id: str, status: str) -> bool:
        with self._lock:
            device = self._devices.get(device_id)
            if not device:
                return False
            device.status = status
            return True
