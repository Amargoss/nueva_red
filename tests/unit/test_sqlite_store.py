from pathlib import Path

from assistant.persistence.sqlite_store import SQLiteStore


def test_sqlite_store_upserts_and_reads_records(tmp_path: Path):
    store = SQLiteStore(tmp_path / "avi.db", "test_store")

    store.upsert("r1", {"id": "r1", "value": 10})
    store.upsert("r2", {"id": "r2", "value": 20})
    store.upsert("r1", {"id": "r1", "value": 99})

    assert store.get("r1")["value"] == 99
    assert len(store.all()) == 2
    assert store.delete("r2") is True
    assert store.get("r2") is None
