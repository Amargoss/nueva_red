from __future__ import annotations

from dataclasses import dataclass, field
from statistics import mean
from typing import Any


@dataclass(slots=True)
class NodeEvaluation:
    node_id: str
    candidate_id: str
    success_rate: float
    average_latency_ms: float
    quality_score: float
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class CollectiveEvaluation:
    candidate_id: str
    node_count: int
    average_success_rate: float
    average_latency_ms: float
    average_quality_score: float
    verdict: str


class CollectiveEvaluator:
    """
    Aggregates multi-node evaluation signals into a collective verdict.
    """

    def evaluate(self, candidate_id: str, node_evaluations: list[NodeEvaluation]) -> CollectiveEvaluation:
        if not node_evaluations:
            return CollectiveEvaluation(
                candidate_id=candidate_id,
                node_count=0,
                average_success_rate=0.0,
                average_latency_ms=0.0,
                average_quality_score=0.0,
                verdict="insufficient_data",
            )

        avg_success = round(mean(item.success_rate for item in node_evaluations), 4)
        avg_latency = round(mean(item.average_latency_ms for item in node_evaluations), 2)
        avg_quality = round(mean(item.quality_score for item in node_evaluations), 4)

        if avg_success >= 0.8 and avg_quality >= 0.75:
            verdict = "promote"
        elif avg_success < 0.5 or avg_quality < 0.4:
            verdict = "rollback"
        else:
            verdict = "continue_canary"

        return CollectiveEvaluation(
            candidate_id=candidate_id,
            node_count=len(node_evaluations),
            average_success_rate=avg_success,
            average_latency_ms=avg_latency,
            average_quality_score=avg_quality,
            verdict=verdict,
        )
