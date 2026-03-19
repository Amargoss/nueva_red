"""Domain models shared across modules."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any
import time


@dataclass
class SkillMetrics:
    latency_ms: float = 500.0
    token_cost: float = 0.001
    success_rate: float = 0.85
    compute_cost: float = 0.001
    usage_count: int = 0


@dataclass
class SkillDescriptor:
    name: str
    description: str
    entrypoint: str
    version: str
    tags: list[str] = field(default_factory=list)
    permissions: list[str] = field(default_factory=list)
    metrics: SkillMetrics = field(default_factory=SkillMetrics)


@dataclass
class PlanStep:
    action: str
    skill_name: str
    objective: str
    params: dict[str, Any] = field(default_factory=dict)


@dataclass
class ExecutionPlan:
    query: str
    steps: list[PlanStep]
    rationale: str
    estimated_latency_ms: float = 0
    estimated_cost: float = 0
    success_probability: float = 0


@dataclass
class Experience:
    query: str
    plan: dict[str, Any]
    outcome: dict[str, Any]
    reward: float
    timestamp: float = field(default_factory=time.time)
