from assistant.core.turn_manager import TurnManager


def test_turn_manager_tracks_turn_state() -> None:
    manager = TurnManager()

    assert manager.is_active() is False

    manager.start_turn()
    assert manager.is_active() is True

    manager.end_turn()
    assert manager.is_active() is False
