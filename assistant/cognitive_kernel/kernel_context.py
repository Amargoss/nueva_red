from __future__ import annotations

from dataclasses import dataclass, field
from time import time
from typing import Any


@dataclass(slots=True)
class KernelContext:
    session_id: str = "default-session"
    user_id: str = "default-user"
    source: str = "pipeline"
    target_device_id: str | None = None
    trace_id: str = "trace-default"
    metadata: dict[str, Any] = field(default_factory=dict)
    created_at: float = field(default_factory=time)
