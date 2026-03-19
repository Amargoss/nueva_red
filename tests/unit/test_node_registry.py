from assistant.discovery.node_registry import NodeRegistry
from assistant.nodes.enums import NodeStatus, NodeType, TransportType
from assistant.nodes.models import NodeHeartbeat, NodeRegistration, NodeStatusEvent


def test_node_registry_registers_node() -> None:
    registry = NodeRegistry()

    registration = NodeRegistration(
        node_id="kitchen-mic-01",
        node_type=NodeType.AUDIO_INPUT,
        transport=TransportType.MQTT,
    )

    node = registry.register(registration)

    assert registry.count() == 1
    assert node.registration.node_id == "kitchen-mic-01"
    assert node.status == NodeStatus.ONLINE


def test_node_registry_updates_heartbeat() -> None:
    registry = NodeRegistry()

    registry.register(
        NodeRegistration(
            node_id="kitchen-mic-01",
            node_type=NodeType.AUDIO_INPUT,
            transport=TransportType.MQTT,
        )
    )

    heartbeat = NodeHeartbeat(
        node_id="kitchen-mic-01",
        status=NodeStatus.DEGRADED,
        metrics={"wifi_rssi": -70},
    )

    node = registry.heartbeat(heartbeat)

    assert node is not None
    assert node.status == NodeStatus.DEGRADED
    assert node.last_heartbeat is not None
    assert node.last_heartbeat.metrics["wifi_rssi"] == -70


def test_node_registry_updates_status_event() -> None:
    registry = NodeRegistry()

    registry.register(
        NodeRegistration(
            node_id="speaker-01",
            node_type=NodeType.SPEAKER,
            transport=TransportType.MQTT,
        )
    )

    event = NodeStatusEvent(
        node_id="speaker-01",
        status=NodeStatus.DEGRADED,
        reason="buffer_underrun",
    )

    node = registry.update_status(event)

    assert node is not None
    assert node.status == NodeStatus.DEGRADED
    assert node.last_status_event is not None
    assert node.last_status_event.reason == "buffer_underrun"


def test_node_registry_marks_offline() -> None:
    registry = NodeRegistry()

    registry.register(
        NodeRegistration(
            node_id="sensor-01",
            node_type=NodeType.SENSOR,
            transport=TransportType.MQTT,
        )
    )

    changed = registry.mark_offline("sensor-01")

    assert changed is True
    assert registry.get("sensor-01").status == NodeStatus.OFFLINE
