from __future__ import annotations

from dataclasses import asdict

from assistant.distributed.node_capability_map import NodeCapabilitySnapshot
from assistant.persistence.sqlite_store import SQLiteStore


class PersistentNodeCapabilityMap:
    """
    SQLite-backed node capability map.
    """

    def __init__(self, sqlite_store: SQLiteStore) -> None:
        self.store = sqlite_store

    def upsert(
        self,
        *,
        node_id: str,
        capabilities: dict[str, str],
        status: str = "online",
        metadata: dict | None = None,
    ) -> None:
        snapshot = NodeCapabilitySnapshot(
            node_id=node_id,
            capabilities=capabilities,
            status=status,
            metadata=metadata or {},
        )
        self.store.upsert(node_id, asdict(snapshot))

    def get(self, node_id: str) -> NodeCapabilitySnapshot | None:
        payload = self.store.get(node_id)
        if payload is None:
            return None
        return NodeCapabilitySnapshot(**payload)

    def all(self) -> list[NodeCapabilitySnapshot]:
        return [NodeCapabilitySnapshot(**item) for item in self.store.all()]

    def set_capability_version(
        self,
        *,
        node_id: str,
        capability_name: str,
        version: str,
    ) -> bool:
        snapshot = self.get(node_id)
        if snapshot is None:
            return False
        snapshot.capabilities[capability_name] = version
        self.store.upsert(node_id, asdict(snapshot))
        return True
