from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True, frozen=True)
class PlanCandidate:
    strategy_name: str
    steps: list[str]
    rationale: str
    score: float
    expected_outcome: str
    fallback_steps: list[str] = field(default_factory=list)


@dataclass(slots=True, frozen=True)
class VerificationCriterion:
    name: str
    description: str
    required: bool = True
