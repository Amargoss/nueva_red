from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timezone


def utc_now():
    return datetime.now(timezone.utc)


@dataclass
class AudioChunk:
    node_id: str
    session_id: str
    sequence: int
    data: bytes
    timestamp: datetime


@dataclass
class Transcript:
    session_id: str
    text: str
    timestamp: datetime
