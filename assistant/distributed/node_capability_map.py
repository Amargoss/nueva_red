from __future__ import annotations

from dataclasses import dataclass, field
from threading import RLock
from time import time
from typing import Any


@dataclass(slots=True)
class NodeCapabilitySnapshot:
    node_id: str
    capabilities: dict[str, str]
    status: str = "online"
    metadata: dict[str, Any] = field(default_factory=dict)
    updated_at: float = field(default_factory=time)


class NodeCapabilityMap:
    """
    Tracks distributed node capabilities and their active versions.
    capabilities format:
        {
            "candidate_id_or_skill_name": "version_or_state"
        }
    """

    def __init__(self) -> None:
        self._snapshots: dict[str, NodeCapabilitySnapshot] = {}
        self._lock = RLock()

    def upsert(
        self,
        *,
        node_id: str,
        capabilities: dict[str, str],
        status: str = "online",
        metadata: dict[str, Any] | None = None,
    ) -> None:
        with self._lock:
            self._snapshots[node_id] = NodeCapabilitySnapshot(
                node_id=node_id,
                capabilities=dict(capabilities),
                status=status,
                metadata=metadata or {},
            )

    def get(self, node_id: str) -> NodeCapabilitySnapshot | None:
        with self._lock:
            return self._snapshots.get(node_id)

    def all(self) -> list[NodeCapabilitySnapshot]:
        with self._lock:
            return list(self._snapshots.values())

    def nodes_with_capability(self, capability_name: str) -> list[NodeCapabilitySnapshot]:
        with self._lock:
            return [
                snapshot
                for snapshot in self._snapshots.values()
                if capability_name in snapshot.capabilities
            ]

    def set_capability_version(
        self,
        *,
        node_id: str,
        capability_name: str,
        version: str,
    ) -> bool:
        with self._lock:
            snapshot = self._snapshots.get(node_id)
            if snapshot is None:
                return False
            snapshot.capabilities[capability_name] = version
            snapshot.updated_at = time()
            return True
