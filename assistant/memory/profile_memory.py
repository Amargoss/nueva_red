from __future__ import annotations

from assistant.memory.contracts import MemoryKind, MemoryRecord, new_memory_id, utc_now_iso
from assistant.persistence.json_store import JsonStore


class ProfileMemory:
    def __init__(self, store: JsonStore | None = None) -> None:
        self.store = store or JsonStore("profile_memory.json")

    def save_preference(self, *, user_id: str, key: str, value: str, source: str = "user") -> MemoryRecord:
        existing = self.latest_preference(user_id=user_id, key=key)
        record = MemoryRecord(
            memory_id=(existing["memory_id"] if existing is not None else new_memory_id("profile")),
            user_id=user_id,
            memory_kind=MemoryKind.PROFILE,
            content={"key": key, "value": value},
            utility_score=0.9,
            recency_score=1.0,
            created_at=utc_now_iso(),
            expires_at=None,
            tags=("profile", key),
            source=source,
        )
        self.store.upsert(record.memory_id, record.to_dict())
        return record

    def latest_preference(self, *, user_id: str, key: str) -> dict | None:
        matches = [
            item
            for item in self.store.all()
            if item.get("user_id") == user_id and item.get("content", {}).get("key") == key
        ]
        return None if not matches else matches[-1]

    def get_preferences(self, *, user_id: str) -> list[dict]:
        return [item for item in self.store.all() if item.get("user_id") == user_id]

    def delete_preference(self, memory_id: str) -> bool:
        return self.store.delete(memory_id)
