from __future__ import annotations

from dataclasses import dataclass

from assistant.learning.experiment_evaluator import ExperimentEvaluation
from assistant.learning.experiment_runner import ExperimentResult
from assistant.skills.marketplace.candidate_models import SkillCandidate


@dataclass(slots=True)
class FitnessBreakdown:
    overall_score: float
    delta_component: float
    confidence_component: float
    stability_component: float
    reusability_component: float


class FitnessEngine:
    """
    Computes fitness for experimental capabilities.
    """

    def score(
        self,
        *,
        candidate: SkillCandidate,
        experiment_result: ExperimentResult,
        evaluation: ExperimentEvaluation,
        confidence: float,
        repeat_count: int,
    ) -> FitnessBreakdown:
        delta_component = max(-1.0, min(1.0, experiment_result.delta * 5.0))
        confidence_component = max(0.0, min(1.0, confidence))

        if evaluation.verdict == "confirmed":
            stability_component = min(1.0, 0.5 + (repeat_count * 0.1))
        elif evaluation.verdict == "inconclusive":
            stability_component = 0.3
        else:
            stability_component = 0.0

        reusability_component = 0.2
        if len(candidate.tool_chain) >= 2:
            reusability_component += 0.2
        if len(candidate.plan_steps) >= 2:
            reusability_component += 0.2
        if candidate.heuristic_basis:
            reusability_component += 0.2
        if "workflow" in candidate.implementation_kind:
            reusability_component += 0.2

        overall = round(
            (delta_component * 0.35)
            + (confidence_component * 0.2)
            + (stability_component * 0.25)
            + (reusability_component * 0.2),
            4,
        )

        return FitnessBreakdown(
            overall_score=overall,
            delta_component=round(delta_component, 4),
            confidence_component=round(confidence_component, 4),
            stability_component=round(stability_component, 4),
            reusability_component=round(reusability_component, 4),
        )
