from assistant.home.context_manager import HomeContextManager
from assistant.home.event_router import HomeEventRouter
from assistant.home.mqtt_home_bridge import MqttHomeBridge
from assistant.integration.contracts import MQTT_TOPIC_SENSORS_EVENTS
from assistant.integration.mqtt_bus import MqttBus


def test_mqtt_home_bridge_routes_sensor_event() -> None:
    bus = MqttBus()
    bus.connect()

    manager = HomeContextManager()
    router = HomeEventRouter(manager)
    bridge = MqttHomeBridge(bus, router)
    bridge.start()

    bus.publish(
        MQTT_TOPIC_SENSORS_EVENTS,
        {
            "node_id": "sensor-kitchen-01",
            "room_id": "kitchen",
            "sensor_type": "motion",
            "event": "motion",
            "value": True,
        },
    )

    room = manager.get_room("kitchen")

    assert room is not None
    assert room.occupied is True
    assert room.last_event_type == "motion"
