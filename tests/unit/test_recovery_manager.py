from pathlib import Path

from assistant.persistence.json_store import JsonStore
from assistant.runtime.recovery_manager import RecoveryManager


def test_recovery_manager_recovers_persisted_state(tmp_path: Path):
    store = JsonStore(tmp_path / "runtime_state.json")
    manager = RecoveryManager(store)

    manager.snapshot([{"id": "a"}, {"id": "b"}])
    result = manager.recover()

    assert result.success is True
    assert result.recovered_items == 2
