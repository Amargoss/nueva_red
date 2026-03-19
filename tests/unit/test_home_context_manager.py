from assistant.home.context_manager import HomeContextManager
from assistant.home.models import HomeEvent


def test_home_context_manager_creates_room_on_event() -> None:
    manager = HomeContextManager()

    event = HomeEvent(
        event_type="presence",
        room_id="living_room",
        source_id="sensor-living-01",
        payload={"value": True},
    )

    room = manager.apply_event(event)

    assert room.room_id == "living_room"
    assert room.occupied is True
    assert room.last_event_type == "presence"


def test_home_context_manager_returns_room() -> None:
    manager = HomeContextManager()

    event = HomeEvent(
        event_type="motion",
        room_id="hallway",
        source_id="sensor-hallway-01",
        payload={"value": False},
    )

    manager.apply_event(event)
    room = manager.get_room("hallway")

    assert room is not None
    assert room.room_id == "hallway"
