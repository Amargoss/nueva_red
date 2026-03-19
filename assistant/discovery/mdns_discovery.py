from __future__ import annotations

from dataclasses import dataclass

from assistant.integration.contracts import MDNS_SERVICE_TYPE


@dataclass(frozen=True)
class MdnsServiceInfo:
    node_id: str
    node_type: str
    protocol_version: str
    transport: str
    room: str | None
    host: str | None = None
    port: int | None = None


class MdnsDiscovery:
    def __init__(self, service_type: str = MDNS_SERVICE_TYPE) -> None:
        self.service_type = service_type
        self._running = False

    @property
    def running(self) -> bool:
        return self._running

    def start(self) -> None:
        self._running = True

    def stop(self) -> None:
        self._running = False

    def discover(self) -> list[MdnsServiceInfo]:
        """
        Sprint 2: implementación stub.
        En Sprint 3/4 se reemplaza por descubrimiento real con zeroconf.
        """
        return []
