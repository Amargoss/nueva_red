from __future__ import annotations

from dataclasses import dataclass, field
from time import time
from typing import Any


@dataclass(slots=True)
class ExperienceRecord:
    record_id: str
    input_text: str
    intent: str | None
    entities: dict[str, Any]
    plan_steps: list[str]
    action_result: dict[str, Any] | None
    response_text: str
    success: bool
    target_device_id: str | None = None
    latency_ms: float | None = None
    source: str = "pipeline"
    anomalies: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    timestamp: float = field(default_factory=time)
