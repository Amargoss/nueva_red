from pathlib import Path

from assistant.persistence.json_store import JsonStore


def test_json_store_persists_items(tmp_path: Path):
    store = JsonStore(tmp_path / "items.json")

    store.append({"id": 1, "name": "a"})
    store.append({"id": 2, "name": "b"})

    items = store.load()

    assert len(items) == 2
    assert items[0]["name"] == "a"
    assert items[1]["name"] == "b"
