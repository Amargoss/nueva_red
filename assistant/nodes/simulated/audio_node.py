from __future__ import annotations

import time
from datetime import datetime, timezone

from assistant.integration.contracts import (
    MQTT_TOPIC_NODES_HEARTBEAT,
    MQTT_TOPIC_NODES_REGISTER,
)
from assistant.integration.mqtt_bus import MqttBus
from assistant.nodes.enums import NodeType, TransportType
from assistant.nodes.models import NodeHeartbeat, NodeRegistration


def utc_now():
    return datetime.now(timezone.utc)


class SimulatedAudioNode:

    def __init__(self, node_id: str, bus: MqttBus):
        self.node_id = node_id
        self.bus = bus
        self.running = False

    def registration_payload(self):
        reg = NodeRegistration(
            node_id=self.node_id,
            node_type=NodeType.AUDIO_INPUT,
            transport=TransportType.LOCAL_SIMULATION,
        )
        return reg.model_dump(mode="json")

    def heartbeat_payload(self):
        hb = NodeHeartbeat(
            node_id=self.node_id,
            status="online",
            metrics={"simulated": True},
        )
        return hb.model_dump(mode="json")

    def register(self):
        self.bus.publish(MQTT_TOPIC_NODES_REGISTER, self.registration_payload())

    def send_heartbeat(self):
        self.bus.publish(MQTT_TOPIC_NODES_HEARTBEAT, self.heartbeat_payload())

    def run(self, interval: float = 2.0):
        self.running = True
        self.register()

        while self.running:
            self.send_heartbeat()
            time.sleep(interval)

    def stop(self):
        self.running = False
