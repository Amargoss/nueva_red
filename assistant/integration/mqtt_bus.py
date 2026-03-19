from __future__ import annotations

import json
import logging
from collections.abc import Callable
from typing import Any

logger = logging.getLogger(__name__)

MessageHandler = Callable[[str, dict[str, Any]], None]


class MqttBus:
    """
    Wrapper ligero y desacoplado sobre un cliente MQTT real.
    En Sprint 2 funciona también como bus en memoria para pruebas.
    """

    def __init__(self) -> None:
        self._handlers: dict[str, list[MessageHandler]] = {}
        self._published: list[tuple[str, dict[str, Any], bool]] = []
        self._connected = False

    @property
    def connected(self) -> bool:
        return self._connected

    @property
    def published_messages(self) -> list[tuple[str, dict[str, Any], bool]]:
        return list(self._published)

    def connect(self) -> None:
        self._connected = True
        logger.info("MQTT bus connected")

    def disconnect(self) -> None:
        self._connected = False
        logger.info("MQTT bus disconnected")

    def subscribe(self, topic: str, handler: MessageHandler) -> None:
        self._handlers.setdefault(topic, []).append(handler)

    def publish(self, topic: str, payload: dict[str, Any], retain: bool = False) -> None:
        if not self._connected:
            raise RuntimeError("MQTT bus is not connected")

        self._published.append((topic, payload, retain))

        for handler in self._handlers.get(topic, []):
            handler(topic, payload)

    def publish_json(self, topic: str, payload_json: str, retain: bool = False) -> None:
        payload = json.loads(payload_json)
        self.publish(topic, payload, retain=retain)
