from __future__ import annotations

from dataclasses import dataclass, field
from time import time
from typing import Any


@dataclass(slots=True)
class NodeHeartbeat:
    node_id: str
    payload: dict[str, Any]
    received_at: float = field(default_factory=time)


class MQTTHeartbeatMonitor:
    """
    Keeps the latest heartbeat seen for each node.
    """

    def __init__(self) -> None:
        self._heartbeats: dict[str, NodeHeartbeat] = {}

    def ingest(self, *, node_id: str, payload: dict[str, Any]) -> None:
        self._heartbeats[node_id] = NodeHeartbeat(node_id=node_id, payload=payload)

    def latest(self, node_id: str) -> NodeHeartbeat | None:
        return self._heartbeats.get(node_id)

    def all(self) -> list[NodeHeartbeat]:
        return list(self._heartbeats.values())
