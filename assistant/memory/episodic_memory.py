from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from assistant.memory.contracts import MemoryKind, MemoryRecord, new_memory_id
from assistant.memory.memory_cleanup import MemoryCleanup
from assistant.persistence.sqlite_store import SQLiteStore


class EpisodicMemory:
    """Governed operational memory with expiration and selective deletion."""

    def __init__(self, store: SQLiteStore | None = None) -> None:
        self.store = store or SQLiteStore("assistant_memory.db", "operational_memory")
        self.cleanup = MemoryCleanup()

    def add_episode(self, episode: dict[str, Any]) -> MemoryRecord:
        record = MemoryRecord(
            memory_id=episode.get("memory_id", new_memory_id("episode")),
            user_id=str(episode.get("user_id", "default-user")),
            memory_kind=MemoryKind.OPERATIONAL,
            content=dict(episode),
            utility_score=float(episode.get("utility_score", 0.6)),
            recency_score=float(episode.get("recency_score", 1.0)),
            created_at=str(episode.get("created_at", datetime.now(timezone.utc).isoformat())),
            expires_at=episode.get("expires_at"),
            tags=tuple(episode.get("tags", ["operational"])),
            source=str(episode.get("source", "episodic_memory")),
            metadata=dict(episode.get("metadata", {})),
        )
        self.store.upsert(record.memory_id, record.to_dict())
        return record

    def recent(self, limit: int = 5) -> list[dict]:
        return self.store.all()[-limit:][::-1]

    def all_records(self) -> list[MemoryRecord]:
        return [MemoryRecord.from_dict(item) for item in self.store.all()]

    def expire(self, *, now: datetime | None = None) -> list[MemoryRecord]:
        records = self.all_records()
        kept, expired = self.cleanup.expire(records, now=now)
        self._replace_all(kept)
        return expired

    def delete_by_tag(self, tag: str) -> list[MemoryRecord]:
        records = self.all_records()
        kept, deleted = self.cleanup.selective_delete(records, lambda record: tag in record.tags)
        self._replace_all(kept)
        return deleted

    def _replace_all(self, records: list[MemoryRecord]) -> None:
        self.store.clear()
        for record in records:
            self.store.upsert(record.memory_id, record.to_dict())
