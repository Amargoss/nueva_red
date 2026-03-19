from assistant.home.context_manager import HomeContextManager
from assistant.home.event_router import HomeEventRouter
from assistant.home.models import HomeEvent


def test_home_event_router_updates_room_context() -> None:
    manager = HomeContextManager()
    router = HomeEventRouter(manager)

    event = HomeEvent(
        event_type="motion",
        room_id="kitchen",
        source_id="sensor-kitchen-01",
        payload={"value": True},
    )

    room = router.route(event)

    assert room.room_id == "kitchen"
    assert room.occupied is True
    assert room.last_event_type == "motion"
    assert len(router.history) == 1
