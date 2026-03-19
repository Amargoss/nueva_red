from __future__ import annotations

from dataclasses import dataclass, field
from threading import RLock
from time import time
from typing import Any


@dataclass(slots=True)
class OperationEvent:
    event_type: str
    payload: dict[str, Any]
    created_at: float = field(default_factory=time)


class OperationsHub:
    """
    Central in-memory operational event hub for runtime, evolution and deployment.
    """

    def __init__(self) -> None:
        self._events: list[OperationEvent] = []
        self._lock = RLock()

    def emit(self, event_type: str, payload: dict[str, Any]) -> None:
        with self._lock:
            self._events.append(OperationEvent(event_type=event_type, payload=payload))

    def all(self) -> list[OperationEvent]:
        with self._lock:
            return list(self._events)

    def latest(self) -> OperationEvent | None:
        with self._lock:
            if not self._events:
                return None
            return self._events[-1]

    def by_type(self, event_type: str) -> list[OperationEvent]:
        with self._lock:
            return [event for event in self._events if event.event_type == event_type]

    def summary(self) -> dict[str, int]:
        with self._lock:
            summary: dict[str, int] = {}
            for event in self._events:
                summary[event.event_type] = summary.get(event.event_type, 0) + 1
            return summary
