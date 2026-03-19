from assistant.integration.mqtt_bus import MqttBus


def test_mqtt_bus_publish_calls_subscriber() -> None:
    bus = MqttBus()
    received: list[tuple[str, dict]] = []

    def handler(topic: str, payload: dict) -> None:
        received.append((topic, payload))

    bus.connect()
    bus.subscribe("avi/test/topic", handler)
    bus.publish("avi/test/topic", {"hello": "world"})

    assert received == [("avi/test/topic", {"hello": "world"})]


def test_mqtt_bus_requires_connection() -> None:
    bus = MqttBus()

    try:
        bus.publish("avi/test/topic", {"x": 1})
        assert False, "Expected RuntimeError when publishing disconnected"
    except RuntimeError as exc:
        assert "not connected" in str(exc).lower()


def test_mqtt_bus_tracks_published_messages() -> None:
    bus = MqttBus()
    bus.connect()

    bus.publish("avi/test/topic", {"a": 1}, retain=True)

    assert bus.published_messages == [
        ("avi/test/topic", {"a": 1}, True)
    ]
