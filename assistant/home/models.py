from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass
class HomeEvent:
    event_type: str
    room_id: str
    source_id: str
    payload: dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=utc_now)


@dataclass
class DeviceState:
    device_id: str
    room_id: str
    device_type: str
    status: str = "unknown"
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class RoomContext:
    room_id: str
    occupied: bool = False
    last_event_type: str | None = None
    last_updated: datetime = field(default_factory=utc_now)
    metadata: dict[str, Any] = field(default_factory=dict)
