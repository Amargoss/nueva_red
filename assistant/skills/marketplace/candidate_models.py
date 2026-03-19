from __future__ import annotations

from dataclasses import dataclass, field
from time import time
from typing import Any


@dataclass(slots=True)
class SkillCandidate:
    candidate_id: str
    name: str
    description: str
    source_hypothesis_id: str | None
    source_genome_id: str | None
    intended_problem: str
    expected_benefit: str
    implementation_kind: str
    tool_chain: list[str]
    plan_steps: list[str]
    heuristic_basis: list[str]
    status: str = "candidate"
    tags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    created_at: float = field(default_factory=time)


@dataclass(slots=True)
class SkillVersion:
    version_id: str
    candidate_id: str
    version_number: int
    state: str
    fitness_score: float | None = None
    notes: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    created_at: float = field(default_factory=time)
