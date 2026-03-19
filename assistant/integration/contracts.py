from __future__ import annotations

from dataclasses import dataclass


PROTOCOL_VERSION = "1.0"


MQTT_TOPIC_NODES_REGISTER = "avi/nodes/register"
MQTT_TOPIC_NODES_HEARTBEAT = "avi/nodes/heartbeat"
MQTT_TOPIC_NODES_STATUS = "avi/nodes/status"
MQTT_TOPIC_AUDIO_INPUT = "avi/audio/input"
MQTT_TOPIC_AUDIO_CONTROL = "avi/audio/control"
MQTT_TOPIC_SPEAKER_PLAY = "avi/speaker/play"
MQTT_TOPIC_SENSORS_EVENTS = "avi/sensors/events"
MQTT_TOPIC_SYSTEM_BROADCAST = "avi/system/broadcast"

MDNS_SERVICE_TYPE = "_avi-node._tcp.local."


@dataclass(frozen=True)
class ContractInfo:
    protocol_version: str = PROTOCOL_VERSION
    mdns_service_type: str = MDNS_SERVICE_TYPE


def all_mqtt_topics() -> tuple[str, ...]:
    return (
        MQTT_TOPIC_NODES_REGISTER,
        MQTT_TOPIC_NODES_HEARTBEAT,
        MQTT_TOPIC_NODES_STATUS,
        MQTT_TOPIC_AUDIO_INPUT,
        MQTT_TOPIC_AUDIO_CONTROL,
        MQTT_TOPIC_SPEAKER_PLAY,
        MQTT_TOPIC_SENSORS_EVENTS,
        MQTT_TOPIC_SYSTEM_BROADCAST,
    )
