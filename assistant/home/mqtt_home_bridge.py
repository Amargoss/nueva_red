from __future__ import annotations

from assistant.home.event_router import HomeEventRouter
from assistant.home.models import HomeEvent
from assistant.integration.contracts import MQTT_TOPIC_SENSORS_EVENTS
from assistant.integration.mqtt_bus import MqttBus


class MqttHomeBridge:
    """
    Escucha eventos MQTT de sensores y los convierte en HomeEvent.
    """

    def __init__(self, bus: MqttBus, router: HomeEventRouter) -> None:
        self.bus = bus
        self.router = router
        self._started = False

    @property
    def started(self) -> bool:
        return self._started

    def start(self) -> None:
        if self._started:
            return

        self.bus.subscribe(MQTT_TOPIC_SENSORS_EVENTS, self._on_sensor_event)
        self._started = True

    def _on_sensor_event(self, topic: str, payload: dict) -> None:
        room_id = payload.get("room_id", "unknown")
        source_id = payload.get("node_id", "unknown")
        event_type = payload.get("event", "unknown")

        event = HomeEvent(
            event_type=event_type,
            room_id=room_id,
            source_id=source_id,
            payload={
                "value": payload.get("value"),
                "sensor_type": payload.get("sensor_type"),
            },
        )

        self.router.route(event)
