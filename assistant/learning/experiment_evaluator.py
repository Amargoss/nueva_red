from __future__ import annotations

from dataclasses import dataclass

from assistant.learning.experiment_runner import ExperimentResult


@dataclass(slots=True)
class ExperimentEvaluation:
    experiment_id: str
    verdict: str
    summary: str
    accepted: bool


class ExperimentEvaluator:
    def __init__(self, *, acceptance_delta: float = 0.03, inconclusive_delta: float = 0.01) -> None:
        self.acceptance_delta = acceptance_delta
        self.inconclusive_delta = inconclusive_delta

    def evaluate(self, result: ExperimentResult) -> ExperimentEvaluation:
        if result.delta >= self.acceptance_delta:
            return ExperimentEvaluation(
                experiment_id=result.experiment_id,
                verdict="confirmed",
                summary="La hipótesis mostró mejora suficiente frente al baseline.",
                accepted=True,
            )

        if result.delta <= -self.inconclusive_delta:
            return ExperimentEvaluation(
                experiment_id=result.experiment_id,
                verdict="rejected",
                summary="La hipótesis degradó el resultado frente al baseline.",
                accepted=False,
            )

        return ExperimentEvaluation(
            experiment_id=result.experiment_id,
            verdict="inconclusive",
            summary="La hipótesis no mostró mejora clara ni degradación concluyente.",
            accepted=False,
        )
