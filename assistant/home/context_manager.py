from __future__ import annotations

from threading import RLock

from assistant.home.models import HomeEvent, RoomContext, utc_now


class HomeContextManager:
    def __init__(self) -> None:
        self._rooms: dict[str, RoomContext] = {}
        self._lock = RLock()

    def ensure_room(self, room_id: str) -> RoomContext:
        with self._lock:
            if room_id not in self._rooms:
                self._rooms[room_id] = RoomContext(room_id=room_id)
            return self._rooms[room_id]

    def apply_event(self, event: HomeEvent) -> RoomContext:
        with self._lock:
            room = self.ensure_room(event.room_id)
            room.last_event_type = event.event_type
            room.last_updated = event.timestamp

            if event.event_type in {"motion", "presence"}:
                room.occupied = bool(event.payload.get("value", True))

            return room

    def get_room(self, room_id: str) -> RoomContext | None:
        with self._lock:
            return self._rooms.get(room_id)

    def all_rooms(self) -> list[RoomContext]:
        with self._lock:
            return list(self._rooms.values())
