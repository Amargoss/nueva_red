from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from threading import RLock

from assistant.nodes.enums import NodeStatus
from assistant.nodes.models import NodeHeartbeat, NodeRegistration, NodeStatusEvent


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass
class RegisteredNode:
    registration: NodeRegistration
    last_seen: datetime
    status: NodeStatus
    last_heartbeat: NodeHeartbeat | None = None
    last_status_event: NodeStatusEvent | None = None

    def mark_seen(self, when: datetime | None = None) -> None:
        self.last_seen = when or utc_now()

    def set_status(self, status: NodeStatus) -> None:
        self.status = status


class NodeRegistry:
    def __init__(self) -> None:
        self._nodes: dict[str, RegisteredNode] = {}
        self._lock = RLock()

    def register(self, registration: NodeRegistration) -> RegisteredNode:
        with self._lock:
            existing = self._nodes.get(registration.node_id)
            now = utc_now()

            if existing:
                existing.registration = registration
                existing.last_seen = now
                existing.status = registration.status
                return existing

            node = RegisteredNode(
                registration=registration,
                last_seen=now,
                status=registration.status,
            )
            self._nodes[registration.node_id] = node
            return node

    def heartbeat(self, heartbeat: NodeHeartbeat) -> RegisteredNode | None:
        with self._lock:
            node = self._nodes.get(heartbeat.node_id)
            if not node:
                return None

            node.last_heartbeat = heartbeat
            node.last_seen = heartbeat.timestamp
            node.status = heartbeat.status
            return node

    def update_status(self, event: NodeStatusEvent) -> RegisteredNode | None:
        with self._lock:
            node = self._nodes.get(event.node_id)
            if not node:
                return None

            node.last_status_event = event
            node.last_seen = event.timestamp
            node.status = event.status
            return node

    def get(self, node_id: str) -> RegisteredNode | None:
        with self._lock:
            return self._nodes.get(node_id)

    def all(self) -> list[RegisteredNode]:
        with self._lock:
            return list(self._nodes.values())

    def ids(self) -> list[str]:
        with self._lock:
            return list(self._nodes.keys())

    def count(self) -> int:
        with self._lock:
            return len(self._nodes)

    def mark_offline(self, node_id: str) -> bool:
        with self._lock:
            node = self._nodes.get(node_id)
            if not node:
                return False
            node.status = NodeStatus.OFFLINE
            node.last_seen = utc_now()
            return True

    def remove(self, node_id: str) -> bool:
        with self._lock:
            return self._nodes.pop(node_id, None) is not None
