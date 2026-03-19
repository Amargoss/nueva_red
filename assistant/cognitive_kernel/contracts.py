from __future__ import annotations

from dataclasses import dataclass, field
from time import time
from typing import Any


@dataclass(slots=True)
class ShadowObservation:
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
    metadata: dict[str, Any] = field(default_factory=dict)
    timestamp: float = field(default_factory=time)

    def to_dict(self) -> dict[str, Any]:
        return {
            "input_text": self.input_text,
            "intent": self.intent,
            "entities": self.entities,
            "plan_steps": self.plan_steps,
            "action_result": self.action_result,
            "response_text": self.response_text,
            "success": self.success,
            "target_device_id": self.target_device_id,
            "latency_ms": self.latency_ms,
            "source": self.source,
            "metadata": self.metadata,
            "timestamp": self.timestamp,
        }


@dataclass(slots=True)
class KernelDecision:
    mode: str
    input_text: str
    intent: str | None
    entities: dict[str, Any]
    plan_steps: list[str]
    target_device_id: str | None = None
    supervisor_payload: dict[str, Any] | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class KernelResponse:
    text: str
    intent: str | None
    plan: list[str]
    action_result: dict[str, Any] | None
    response_text: str
    audio_response: bytes | None
    source_mode: str
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        payload = {
            "text": self.text,
            "intent": self.intent,
            "plan": self.plan,
            "action_result": self.action_result,
            "response_text": self.response_text,
            "audio_response": self.audio_response,
            "source_mode": self.source_mode,
        }
        payload.update(self.metadata)
        return payload
