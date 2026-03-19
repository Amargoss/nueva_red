from __future__ import annotations

from dataclasses import dataclass

from assistant.learning.experience_models import ExperienceRecord
from assistant.learning.experiment_evaluator import ExperimentEvaluation


@dataclass(slots=True)
class RewardBreakdown:
    total_reward: float
    success_component: float
    latency_component: float
    plan_complexity_component: float
    experiment_component: float


class RewardEngine:
    """
    Composite reward model for evolutionary learning.

    Reward factors:
    - success
    - latency
    - plan complexity
    - experiment outcome
    """

    def score_experience(
        self,
        record: ExperienceRecord,
    ) -> RewardBreakdown:
        success_component = 1.0 if record.success else -1.0

        latency_ms = record.latency_ms or 0.0
        if latency_ms <= 300:
            latency_component = 0.4
        elif latency_ms <= 1000:
            latency_component = 0.1
        elif latency_ms <= 2000:
            latency_component = -0.2
        else:
            latency_component = -0.5

        plan_length = len(record.plan_steps)
        if plan_length <= 1:
            plan_complexity_component = 0.25
        elif plan_length <= 3:
            plan_complexity_component = 0.1
        elif plan_length <= 5:
            plan_complexity_component = -0.1
        else:
            plan_complexity_component = -0.3

        total = round(
            success_component + latency_component + plan_complexity_component,
            4,
        )

        return RewardBreakdown(
            total_reward=total,
            success_component=success_component,
            latency_component=latency_component,
            plan_complexity_component=plan_complexity_component,
            experiment_component=0.0,
        )

    def score_experiment(
        self,
        evaluation: ExperimentEvaluation,
        delta: float,
    ) -> RewardBreakdown:
        if evaluation.verdict == "confirmed":
            experiment_component = 1.0 + max(0.0, delta)
        elif evaluation.verdict == "rejected":
            experiment_component = -1.0 + min(0.0, delta)
        else:
            experiment_component = -0.1

        total = round(experiment_component, 4)

        return RewardBreakdown(
            total_reward=total,
            success_component=0.0,
            latency_component=0.0,
            plan_complexity_component=0.0,
            experiment_component=round(experiment_component, 4),
        )
