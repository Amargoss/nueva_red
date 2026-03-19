from pathlib import Path

from assistant.persistence.json_store import JsonStore
from assistant.runtime.runtime_snapshot import RuntimeSnapshotManager


def test_runtime_snapshot_manager_persists_snapshots(tmp_path: Path):
    store = JsonStore(tmp_path / "snapshots.json")
    manager = RuntimeSnapshotManager(store)

    snapshot = manager.create_snapshot(
        snapshot_id="snap-1",
        operations_summary={"runtime_text_processed": 3},
        active_nodes=["node-2", "node-1"],
    )

    items = manager.all()

    assert snapshot.snapshot_id == "snap-1"
    assert len(items) == 1
    assert items[0]["active_nodes"] == ["node-1", "node-2"]
