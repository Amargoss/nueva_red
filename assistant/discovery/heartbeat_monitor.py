from __future__ import annotations

from datetime import datetime, timedelta, timezone

from assistant.discovery.node_registry import NodeRegistry
from assistant.nodes.enums import NodeStatus


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class HeartbeatMonitor:
    def __init__(self, registry: NodeRegistry, ttl_seconds: int = 30) -> None:
        self.registry = registry
        self.ttl_seconds = ttl_seconds

    def expired_node_ids(self, now: datetime | None = None) -> list[str]:
        current = now or utc_now()
        cutoff = current - timedelta(seconds=self.ttl_seconds)

        expired: list[str] = []
        for node in self.registry.all():
            if node.last_seen < cutoff and node.status != NodeStatus.OFFLINE:
                expired.append(node.registration.node_id)

        return expired

    def sweep(self, now: datetime | None = None) -> list[str]:
        expired = self.expired_node_ids(now=now)
        for node_id in expired:
            self.registry.mark_offline(node_id)
        return expired
