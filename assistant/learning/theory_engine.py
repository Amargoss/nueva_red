from __future__ import annotations

from dataclasses import dataclass, field
from time import time
from typing import Any

from assistant.learning.experiment_evaluator import ExperimentEvaluation
from assistant.learning.experiment_runner import ExperimentResult
from assistant.learning.hypothesis_models import Hypothesis


@dataclass(slots=True)
class Theory:
    theory_id: str
    title: str
    statement: str
    scope: str
    supporting_hypothesis_ids: list[str]
    supporting_experiment_ids: list[str]
    confidence: float
    status: str = "proposed"
    principles: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    created_at: float = field(default_factory=time)


class TheoryEngine:
    """
    Builds reusable explanatory theories from confirmed hypotheses and experiments.
    """

    def build(
        self,
        *,
        hypotheses: list[Hypothesis],
        experiment_results: list[ExperimentResult],
        evaluations: list[ExperimentEvaluation],
    ) -> list[Theory]:
        confirmed_experiment_ids = {
            evaluation.experiment_id
            for evaluation in evaluations
            if evaluation.verdict == "confirmed"
        }

        theories: list[Theory] = []
        for hypothesis in hypotheses:
            matching_results = [
                result
                for result in experiment_results
                if result.hypothesis_id == hypothesis.hypothesis_id
                and result.experiment_id in confirmed_experiment_ids
            ]
            if not matching_results:
                continue

            avg_delta = sum(result.delta for result in matching_results) / len(matching_results)
            confidence = min(1.0, max(0.4, hypothesis.confidence * (1.0 + avg_delta)))

            theory = Theory(
                theory_id=f"theory-{hypothesis.hypothesis_id}",
                title=f"Theory derived from {hypothesis.title}",
                statement=self._build_statement(hypothesis),
                scope=self._infer_scope(hypothesis),
                supporting_hypothesis_ids=[hypothesis.hypothesis_id],
                supporting_experiment_ids=[result.experiment_id for result in matching_results],
                confidence=round(confidence, 4),
                status="candidate",
                principles=self._derive_principles(hypothesis),
                metadata={
                    "average_delta": round(avg_delta, 4),
                    "test_strategy": hypothesis.test_strategy,
                },
            )
            theories.append(theory)

        return theories

    def _build_statement(self, hypothesis: Hypothesis) -> str:
        return (
            f"Cuando se aplica la estrategia '{hypothesis.test_strategy}', "
            f"la afirmación '{hypothesis.claim}' muestra evidencia de mejora."
        )

    def _infer_scope(self, hypothesis: Hypothesis) -> str:
        if "tool" in hypothesis.test_strategy:
            return "tool_chain_optimization"
        if "plan" in hypothesis.test_strategy:
            return "plan_optimization"
        if "skill" in hypothesis.test_strategy:
            return "skill_emergence"
        if "latency" in hypothesis.test_strategy:
            return "performance_optimization"
        return "general_reasoning"

    def _derive_principles(self, hypothesis: Hypothesis) -> list[str]:
        principles: list[str] = []

        if "plan" in hypothesis.test_strategy:
            principles.append("Reducir complejidad estructural puede mejorar rendimiento.")
        if "tool" in hypothesis.test_strategy:
            principles.append("Cadenas de tools repetidas son candidatas a compactación.")
        if "latency" in hypothesis.test_strategy:
            principles.append("Latencia recurrente sugiere estructura optimizable.")
        if "skill" in hypothesis.test_strategy:
            principles.append("Flujos repetidos pueden encapsularse como capacidades.")

        if not principles:
            principles.append("La evidencia experimental debe preceder la generalización.")

        return principles
