from __future__ import annotations

from dataclasses import dataclass

from assistant.learning.experiment_evaluator import ExperimentEvaluation
from assistant.learning.experiment_runner import ExperimentResult
from assistant.learning.hypothesis_models import Hypothesis


@dataclass(slots=True)
class ReflectionInsight:
    insight_type: str
    message: str
    severity: str
    hypothesis_id: str | None = None
    experiment_id: str | None = None


class ReflectionEngine:
    """
    Produces structured reflective insights over hypotheses and experiment outcomes.
    """

    def reflect_on_experiment(
        self,
        *,
        hypothesis: Hypothesis,
        result: ExperimentResult,
        evaluation: ExperimentEvaluation,
    ) -> list[ReflectionInsight]:
        insights: list[ReflectionInsight] = []

        if evaluation.verdict == "confirmed":
            insights.append(
                ReflectionInsight(
                    insight_type="confirmed_hypothesis",
                    message=f"La hipótesis '{hypothesis.title}' mostró mejora real.",
                    severity="info",
                    hypothesis_id=hypothesis.hypothesis_id,
                    experiment_id=result.experiment_id,
                )
            )

        elif evaluation.verdict == "rejected":
            insights.append(
                ReflectionInsight(
                    insight_type="rejected_hypothesis",
                    message=f"La hipótesis '{hypothesis.title}' degradó el resultado o no fue útil.",
                    severity="warning",
                    hypothesis_id=hypothesis.hypothesis_id,
                    experiment_id=result.experiment_id,
                )
            )

        else:
            insights.append(
                ReflectionInsight(
                    insight_type="inconclusive_hypothesis",
                    message=f"La hipótesis '{hypothesis.title}' requiere más evidencia.",
                    severity="info",
                    hypothesis_id=hypothesis.hypothesis_id,
                    experiment_id=result.experiment_id,
                )
            )

        if result.delta < 0:
            insights.append(
                ReflectionInsight(
                    insight_type="negative_delta",
                    message="El experimento produjo una degradación respecto al baseline.",
                    severity="warning",
                    hypothesis_id=hypothesis.hypothesis_id,
                    experiment_id=result.experiment_id,
                )
            )

        if result.delta > 0.1:
            insights.append(
                ReflectionInsight(
                    insight_type="strong_gain",
                    message="La ganancia detectada es lo bastante alta como para considerar promoción futura.",
                    severity="info",
                    hypothesis_id=hypothesis.hypothesis_id,
                    experiment_id=result.experiment_id,
                )
            )

        return insights
