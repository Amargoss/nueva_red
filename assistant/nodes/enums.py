from enum import Enum


class NodeType(str, Enum):
    AUDIO_INPUT = "audio_input"
    SPEAKER = "speaker"
    SENSOR = "sensor"
    CAMERA = "camera"
    HYBRID = "hybrid"


class TransportType(str, Enum):
    MQTT = "mqtt"
    WEBSOCKET = "websocket"
    HTTP_STREAM = "http_stream"
    LOCAL_SIMULATION = "local_simulation"


class NodeStatus(str, Enum):
    ONLINE = "online"
    OFFLINE = "offline"
    DEGRADED = "degraded"
    UNKNOWN = "unknown"


class CapabilityType(str, Enum):
    MIC = "mic"
    SPEAKER = "speaker"
    WAKE_WORD = "wake_word"
    MOTION = "motion"
    PRESENCE = "presence"
    TEMPERATURE = "temperature"
    HUMIDITY = "humidity"
    CAMERA = "camera"
    LIGHT_CONTROL = "light_control"
    RELAY_CONTROL = "relay_control"
