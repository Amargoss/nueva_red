from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import uuid4


class MemoryKind(str, Enum):
    CONVERSATION = "conversation"
    PROFILE = "profile"
    OPERATIONAL = "operational"
    STRATEGIC = "strategic"


@dataclass(slots=True, frozen=True)
class MemoryRecord:
    memory_id: str
    user_id: str
    memory_kind: MemoryKind
    content: dict[str, Any]
    utility_score: float
    recency_score: float
    created_at: str
    expires_at: str | None = None
    tags: tuple[str, ...] = ()
    source: str = "system"
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["memory_kind"] = self.memory_kind.value
        payload["tags"] = list(self.tags)
        return payload

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "MemoryRecord":
        return cls(
            memory_id=str(payload["memory_id"]),
            user_id=str(payload["user_id"]),
            memory_kind=MemoryKind(payload["memory_kind"]),
            content=dict(payload.get("content", {})),
            utility_score=float(payload.get("utility_score", 0.0)),
            recency_score=float(payload.get("recency_score", 0.0)),
            created_at=str(payload["created_at"]),
            expires_at=payload.get("expires_at"),
            tags=tuple(payload.get("tags", [])),
            source=str(payload.get("source", "system")),
            metadata=dict(payload.get("metadata", {})),
        )


def new_memory_id(prefix: str) -> str:
    return f"{prefix}-{uuid4().hex}"


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()
