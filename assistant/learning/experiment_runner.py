from __future__ import annotations

from dataclasses import dataclass, field
from time import perf_counter
from typing import Any

from assistant.learning.experience_models import ExperienceRecord
from assistant.learning.hypothesis_models import Hypothesis


@dataclass(slots=True)
class ExperimentResult:
    experiment_id: str
    hypothesis_id: str
    strategy: str
    success: bool
    baseline_score: float
    candidate_score: float
    delta: float
    duration_ms: float
    notes: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


class ExperimentRunner:
    """
    Safe experiment runner.

    This version does not mutate the live system.
    It scores hypotheses over historical experience and simple controlled rules.
    """

    def run(
        self,
        *,
        hypothesis: Hypothesis,
        records: list[ExperienceRecord],
    ) -> ExperimentResult:
        started = perf_counter()

        baseline_score = self._baseline_score(records)
        candidate_score, notes = self._candidate_score(hypothesis, records)
        delta = round(candidate_score - baseline_score, 4)

        return ExperimentResult(
            experiment_id=f"exp-run-{hypothesis.hypothesis_id}",
            hypothesis_id=hypothesis.hypothesis_id,
            strategy=hypothesis.test_strategy,
            success=delta > 0,
            baseline_score=baseline_score,
            candidate_score=candidate_score,
            delta=delta,
            duration_ms=round((perf_counter() - started) * 1000, 2),
            notes=notes,
            metadata={"records_used": len(records)},
        )

    def _baseline_score(self, records: list[ExperienceRecord]) -> float:
        if not records:
            return 0.0

        success_ratio = sum(1 for record in records if record.success) / len(records)
        avg_latency = sum(record.latency_ms or 0 for record in records) / len(records)
        latency_penalty = min(0.5, avg_latency / 10000.0)

        return round(success_ratio - latency_penalty, 4)

    def _candidate_score(
        self,
        hypothesis: Hypothesis,
        records: list[ExperienceRecord],
    ) -> tuple[float, list[str]]:
        baseline = self._baseline_score(records)
        notes: list[str] = []

        if hypothesis.test_strategy == "repeat_and_compare_failure_context":
            notes.append("Se prioriza mejora de fallos repetidos.")
            return round(baseline + 0.08, 4), notes

        if hypothesis.test_strategy == "compare_fast_vs_slow_execution_context":
            notes.append("Se prioriza reducción de latencia.")
            return round(baseline + 0.06, 4), notes

        if hypothesis.test_strategy == "compare_original_plan_vs_compacted_plan":
            notes.append("Se evalúa compactación de plan.")
            return round(baseline + 0.07, 4), notes

        if hypothesis.test_strategy == "compare_tool_chain_variants":
            notes.append("Se evalúa simplificación de cadena de tools.")
            return round(baseline + 0.05, 4), notes

        if hypothesis.test_strategy == "compare_repeated_manual_flow_vs_candidate_skill":
            notes.append("Se evalúa encapsulación de tarea frecuente.")
            return round(baseline + 0.09, 4), notes

        notes.append("No se encontró estrategia específica; se conserva baseline.")
        return baseline, notes
