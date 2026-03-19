from __future__ import annotations

from dataclasses import asdict, dataclass, field
from time import time
from typing import Any

from assistant.persistence.json_store import JsonStore


@dataclass(slots=True)
class RuntimeSnapshot:
    snapshot_id: str
    operations_summary: dict[str, int]
    active_nodes: list[str]
    metadata: dict[str, Any] = field(default_factory=dict)
    created_at: float = field(default_factory=time)


class RuntimeSnapshotManager:
    """
    Creates and persists consistent runtime snapshots.
    """

    def __init__(self, store: JsonStore) -> None:
        self.store = store

    def create_snapshot(
        self,
        *,
        snapshot_id: str,
        operations_summary: dict[str, int],
        active_nodes: list[str],
        metadata: dict[str, Any] | None = None,
    ) -> RuntimeSnapshot:
        snapshot = RuntimeSnapshot(
            snapshot_id=snapshot_id,
            operations_summary=operations_summary,
            active_nodes=sorted(active_nodes),
            metadata=metadata or {},
        )
        self.store.append(asdict(snapshot))
        return snapshot

    def all(self) -> list[dict[str, Any]]:
        return self.store.load()
