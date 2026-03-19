from __future__ import annotations

from assistant.discovery.heartbeat_monitor import HeartbeatMonitor
from assistant.discovery.mdns_discovery import MdnsDiscovery
from assistant.discovery.node_registry import NodeRegistry
from assistant.integration.contracts import (
    MQTT_TOPIC_NODES_HEARTBEAT,
    MQTT_TOPIC_NODES_REGISTER,
    MQTT_TOPIC_NODES_STATUS,
)
from assistant.integration.mqtt_bus import MqttBus
from assistant.nodes.models import NodeHeartbeat, NodeRegistration, NodeStatusEvent


class ServiceRegistry:
    def __init__(
        self,
        registry: NodeRegistry,
        mqtt_bus: MqttBus,
        mdns_discovery: MdnsDiscovery,
        heartbeat_monitor: HeartbeatMonitor,
    ) -> None:
        self.registry = registry
        self.mqtt_bus = mqtt_bus
        self.mdns_discovery = mdns_discovery
        self.heartbeat_monitor = heartbeat_monitor
        self._started = False

    @property
    def started(self) -> bool:
        return self._started

    def start(self) -> None:
        if self._started:
            return

        self.mqtt_bus.connect()
        self.mdns_discovery.start()

        self.mqtt_bus.subscribe(MQTT_TOPIC_NODES_REGISTER, self._on_register)
        self.mqtt_bus.subscribe(MQTT_TOPIC_NODES_HEARTBEAT, self._on_heartbeat)
        self.mqtt_bus.subscribe(MQTT_TOPIC_NODES_STATUS, self._on_status)

        self._started = True

    def stop(self) -> None:
        if not self._started:
            return

        self.mdns_discovery.stop()
        self.mqtt_bus.disconnect()
        self._started = False

    def sweep_expired_nodes(self) -> list[str]:
        return self.heartbeat_monitor.sweep()

    def _on_register(self, topic: str, payload: dict) -> None:
        registration = NodeRegistration(**payload)
        self.registry.register(registration)

    def _on_heartbeat(self, topic: str, payload: dict) -> None:
        heartbeat = NodeHeartbeat(**payload)
        self.registry.heartbeat(heartbeat)

    def _on_status(self, topic: str, payload: dict) -> None:
        status_event = NodeStatusEvent(**payload)
        self.registry.update_status(status_event)
