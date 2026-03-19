from datetime import datetime, timedelta, timezone

from assistant.discovery.heartbeat_monitor import HeartbeatMonitor
from assistant.discovery.node_registry import NodeRegistry
from assistant.nodes.enums import NodeStatus, NodeType, TransportType
from assistant.nodes.models import NodeRegistration


def test_heartbeat_monitor_marks_expired_nodes_offline() -> None:
    registry = NodeRegistry()

    node = registry.register(
        NodeRegistration(
            node_id="old-node",
            node_type=NodeType.AUDIO_INPUT,
            transport=TransportType.MQTT,
        )
    )

    node.last_seen = datetime.now(timezone.utc) - timedelta(seconds=60)

    monitor = HeartbeatMonitor(registry=registry, ttl_seconds=30)
    expired = monitor.sweep()

    assert expired == ["old-node"]
    assert registry.get("old-node").status == NodeStatus.OFFLINE


def test_heartbeat_monitor_does_not_expire_recent_nodes() -> None:
    registry = NodeRegistry()

    node = registry.register(
        NodeRegistration(
            node_id="fresh-node",
            node_type=NodeType.SENSOR,
            transport=TransportType.MQTT,
        )
    )

    node.last_seen = datetime.now(timezone.utc) - timedelta(seconds=5)

    monitor = HeartbeatMonitor(registry=registry, ttl_seconds=30)
    expired = monitor.sweep()

    assert expired == []
    assert registry.get("fresh-node").status == NodeStatus.ONLINE
