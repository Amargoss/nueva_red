from __future__ import annotations

from datetime import datetime, timezone
from typing import Callable

from assistant.memory.contracts import MemoryRecord


class MemoryCleanup:
    def expire(self, records: list[MemoryRecord], *, now: datetime | None = None) -> tuple[list[MemoryRecord], list[MemoryRecord]]:
        now = now or datetime.now(timezone.utc)
        active: list[MemoryRecord] = []
        expired: list[MemoryRecord] = []
        for record in records:
            if record.expires_at is None:
                active.append(record)
                continue
            if datetime.fromisoformat(record.expires_at) <= now:
                expired.append(record)
            else:
                active.append(record)
        return active, expired

    def selective_delete(
        self,
        records: list[MemoryRecord],
        predicate: Callable[[MemoryRecord], bool],
    ) -> tuple[list[MemoryRecord], list[MemoryRecord]]:
        kept: list[MemoryRecord] = []
        deleted: list[MemoryRecord] = []
        for record in records:
            if predicate(record):
                deleted.append(record)
            else:
                kept.append(record)
        return kept, deleted
