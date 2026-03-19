from __future__ import annotations

import time

from assistant.integration.contracts import (
    MQTT_TOPIC_NODES_HEARTBEAT,
    MQTT_TOPIC_NODES_REGISTER,
)
from assistant.integration.mqtt_bus import MqttBus
from assistant.nodes.enums import NodeType, TransportType
from assistant.nodes.models import NodeHeartbeat, NodeRegistration


class SimulatedSpeakerNode:

    def __init__(self, node_id: str, bus: MqttBus):
        self.node_id = node_id
        self.bus = bus
        self.running = False

    def register(self):
        reg = NodeRegistration(
            node_id=self.node_id,
            node_type=NodeType.SPEAKER,
            transport=TransportType.LOCAL_SIMULATION,
        )
        self.bus.publish(MQTT_TOPIC_NODES_REGISTER, reg.model_dump(mode="json"))

    def heartbeat(self):
        hb = NodeHeartbeat(
            node_id=self.node_id,
            status="online",
        )
        self.bus.publish(MQTT_TOPIC_NODES_HEARTBEAT, hb.model_dump(mode="json"))

    def run(self, interval: float = 3.0):
        self.running = True
        self.register()

        while self.running:
            self.heartbeat()
            time.sleep(interval)

    def stop(self):
        self.running = False
