from __future__ import annotations

from dataclasses import dataclass, field
from time import time
from typing import Any


@dataclass(slots=True)
class TaskGenome:
    genome_id: str
    mission_type: str
    input_text: str
    intent: str | None
    entities: dict[str, Any]
    constraints: dict[str, Any]
    plan_steps: list[str]
    tool_chain: list[str]
    suggested_heuristics: list[str]
    expected_outcome: str
    tags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    created_at: float = field(default_factory=time)

    def signature(self) -> str:
        steps = "|".join(self.plan_steps)
        tools = "|".join(self.tool_chain)
        heuristics = "|".join(self.suggested_heuristics)
        return f"{self.mission_type}::{self.intent}::{steps}::{tools}::{heuristics}"

    def to_dict(self) -> dict[str, Any]:
        return {
            "genome_id": self.genome_id,
            "mission_type": self.mission_type,
            "input_text": self.input_text,
            "intent": self.intent,
            "entities": self.entities,
            "constraints": self.constraints,
            "plan_steps": self.plan_steps,
            "tool_chain": self.tool_chain,
            "suggested_heuristics": self.suggested_heuristics,
            "expected_outcome": self.expected_outcome,
            "tags": self.tags,
            "metadata": self.metadata,
            "created_at": self.created_at,
        }
