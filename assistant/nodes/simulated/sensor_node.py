from __future__ import annotations

import random
import time

from assistant.integration.contracts import (
    MQTT_TOPIC_NODES_HEARTBEAT,
    MQTT_TOPIC_NODES_REGISTER,
    MQTT_TOPIC_SENSORS_EVENTS,
)
from assistant.integration.mqtt_bus import MqttBus
from assistant.nodes.enums import NodeType, TransportType
from assistant.nodes.models import NodeHeartbeat, NodeRegistration


class SimulatedSensorNode:
    def __init__(self, node_id: str, bus: MqttBus, room_id: str = "unknown"):
        self.node_id = node_id
        self.bus = bus
        self.room_id = room_id
        self.running = False

    def register(self):
        reg = NodeRegistration(
            node_id=self.node_id,
            node_type=NodeType.SENSOR,
            transport=TransportType.LOCAL_SIMULATION,
            room=self.room_id,
        )
        self.bus.publish(MQTT_TOPIC_NODES_REGISTER, reg.model_dump(mode="json"))

    def heartbeat(self):
        hb = NodeHeartbeat(node_id=self.node_id, status="online")
        self.bus.publish(MQTT_TOPIC_NODES_HEARTBEAT, hb.model_dump(mode="json"))

    def emit_event(self):
        event = {
            "node_id": self.node_id,
            "room_id": self.room_id,
            "sensor_type": "motion",
            "event": "motion",
            "value": random.choice([True, False]),
        }

        self.bus.publish(MQTT_TOPIC_SENSORS_EVENTS, event)

    def run(self, interval: float = 4.0):
        self.running = True
        self.register()

        while self.running:
            self.heartbeat()
            self.emit_event()
            time.sleep(interval)

    def stop(self):
        self.running = False
