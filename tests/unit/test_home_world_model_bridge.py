from assistant.home.context_manager import HomeContextManager
from assistant.home.models import HomeEvent
from assistant.home.world_model_bridge import HomeWorldModelBridge


def test_home_world_model_bridge_syncs_rooms() -> None:
    manager = HomeContextManager()

    manager.apply_event(
        HomeEvent(
            event_type="motion",
            room_id="kitchen",
            source_id="sensor-kitchen-01",
            payload={"value": True},
        )
    )

    store = {}
    bridge = HomeWorldModelBridge(manager, store)

    result = bridge.sync()

    assert "home" in result
    assert "rooms" in result["home"]
    assert result["home"]["rooms"]["kitchen"]["occupied"] is True
