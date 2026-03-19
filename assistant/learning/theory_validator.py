from __future__ import annotations

from dataclasses import dataclass

from assistant.learning.experiment_evaluator import ExperimentEvaluation
from assistant.learning.theory_engine import Theory


@dataclass(slots=True)
class TheoryValidationResult:
    theory_id: str
    verdict: str
    updated_confidence: float
    message: str


class TheoryValidator:
    """
    Updates theory confidence based on additional experimental evidence.
    """

    def validate(
        self,
        *,
        theory: Theory,
        evaluations: list[ExperimentEvaluation],
    ) -> TheoryValidationResult:
        confirmed = sum(1 for item in evaluations if item.verdict == "confirmed")
        rejected = sum(1 for item in evaluations if item.verdict == "rejected")
        inconclusive = sum(1 for item in evaluations if item.verdict == "inconclusive")

        confidence = theory.confidence
        confidence += confirmed * 0.05
        confidence -= rejected * 0.08
        confidence -= inconclusive * 0.01
        confidence = round(min(1.0, max(0.0, confidence)), 4)

        if confirmed > rejected:
            verdict = "strengthened"
            theory.status = "supported"
            message = "La teoría se fortaleció con evidencia nueva."
        elif rejected > confirmed:
            verdict = "weakened"
            theory.status = "challenged"
            message = "La teoría perdió fuerza frente a evidencia nueva."
        else:
            verdict = "stable"
            theory.status = "candidate"
            message = "La teoría se mantiene sin cambio concluyente."

        theory.confidence = confidence

        return TheoryValidationResult(
            theory_id=theory.theory_id,
            verdict=verdict,
            updated_confidence=confidence,
            message=message,
        )
