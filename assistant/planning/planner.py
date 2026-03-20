from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from time import time
from typing import Any

from assistant.genome.genome_builder import GenomeBuilder
from assistant.genome.genome_library import GenomeLibrary
from assistant.learning.experience_models import ExperienceRecord
from assistant.learning.theory_engine import Theory
from assistant.planning.contracts import PlanCandidate, VerificationCriterion
from assistant.planning.heuristics.heuristic_selector import HeuristicSelector
from assistant.planning.meta_heuristics.meta_selector import MetaHeuristicSelector


@dataclass(slots=True)
class Plan:
    steps: list[str]
    intent: str | None = None
    entities: dict[str, Any] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)
    candidates: list[PlanCandidate] = field(default_factory=list)
    selected_strategy: str = ""
    rationale: str = ""
    fallback_steps: list[str] = field(default_factory=list)
    verification_checks: list[VerificationCriterion] = field(default_factory=list)
    replan_count: int = 0


@dataclass(slots=True, frozen=True)
class StrategyOutcomeRecord:
    strategy_name: str
    mission_type: str
    success: bool
    latency_ms: float
    recorded_at: float
    evidence_weight: float


class Planner(ABC):
    @abstractmethod
    def plan(self, intent: str | None, entities: dict[str, Any]) -> Plan:
        raise NotImplementedError


class LegacyPlanningAdapter(Planner):
    def __init__(self, legacy_planner: Any) -> None:
        self.legacy_planner = legacy_planner

    def plan(self, intent: str | None, entities: dict[str, Any]) -> Plan:
        raw = self.legacy_planner.plan(intent, entities)

        if isinstance(raw, Plan):
            return raw

        steps = getattr(raw, "steps", None)
        if isinstance(steps, list):
            return Plan(
                steps=[str(step) for step in steps],
                intent=intent,
                entities=entities,
            )

        if isinstance(raw, list):
            return Plan(
                steps=[str(step) for step in raw],
                intent=intent,
                entities=entities,
            )

        return Plan(
            steps=["respond"],
            intent=intent,
            entities=entities,
            metadata={"adapter_fallback": True},
        )


class GenomeAwarePlanner(Planner):
    """Planner enriched with comparative strategies, rationale and operational evidence."""

    def __init__(
        self,
        *,
        base_planner: Planner | Any,
        heuristic_selector: HeuristicSelector | None = None,
        genome_builder: GenomeBuilder | None = None,
        genome_library: GenomeLibrary | None = None,
        meta_selector: MetaHeuristicSelector | None = None,
    ) -> None:
        self.base_planner = base_planner if isinstance(base_planner, Planner) else LegacyPlanningAdapter(base_planner)
        self.heuristic_selector = heuristic_selector or HeuristicSelector()
        self.genome_builder = genome_builder or GenomeBuilder()
        self.genome_library = genome_library or GenomeLibrary()
        self.meta_selector = meta_selector or MetaHeuristicSelector()
        self._strategy_history: list[StrategyOutcomeRecord] = []

    def plan(self, intent: str | None, entities: dict[str, Any]) -> Plan:
        base_plan = self.base_planner.plan(intent, entities)
        mission_type = str(intent or "unknown")
        excluded_strategies = set(str(item) for item in entities.get("excluded_strategies", []))
        failure_context = [str(item) for item in entities.get("failure_context", [])]
        replan_count = int(entities.get("replan_count", 0))

        synthetic_record = ExperienceRecord(
            record_id=f"synthetic-planning-record-{replan_count}",
            input_text=str(entities.get("raw_text", intent or "")),
            intent=intent,
            entities=entities,
            plan_steps=list(base_plan.steps),
            action_result={"used_tools": [], "failure_context": failure_context},
            response_text="",
            success=not bool(failure_context),
            source="planner",
        )

        genome = self.genome_builder.build_from_experience(synthetic_record)
        self.genome_library.add(genome)

        heuristic_payload = self.heuristic_selector.apply(genome)
        selected_names = self.heuristic_selector.select_names(genome)
        meta_result = self.meta_selector.apply(
            genome=genome,
            theories=[
                Theory(
                    theory_id="planning-1",
                    title="Planning optimization",
                    statement="Prefer comparative planning for heuristic-rich missions",
                    scope="plan_optimization",
                    supporting_hypothesis_ids=["h-1"],
                    supporting_experiment_ids=["exp-1"],
                    confidence=0.7,
                )
            ],
        )

        candidates = self._build_candidates(
            base_steps=base_plan.steps,
            heuristic_names=selected_names,
            heuristic_payload=heuristic_payload,
            mission_type=mission_type,
            excluded_strategies=excluded_strategies,
            failure_context=failure_context,
        )
        selected_candidate = max(candidates, key=lambda candidate: candidate.score)
        evidence_summary = self._evidence_summary(mission_type)
        metadata = dict(base_plan.metadata)
        metadata.update(
            {
                "genome_id": genome.genome_id,
                "heuristics": list(heuristic_payload.keys()),
                "meta_heuristic": getattr(meta_result, "strategy", "explore_then_optimize"),
                "historical_evidence_count": evidence_summary["count"],
                "historical_success_rate": evidence_summary["success_rate"],
                "historical_avg_latency_ms": evidence_summary["avg_latency_ms"],
                "excluded_strategies": list(excluded_strategies),
                "failure_context": list(failure_context),
            }
        )

        rationale_parts = [
            f"selected `{selected_candidate.strategy_name}`",
            f"heuristics={selected_names}",
            f"historical_success_rate={evidence_summary['success_rate']}",
            f"historical_avg_latency_ms={evidence_summary['avg_latency_ms']}",
        ]
        if failure_context:
            rationale_parts.append(f"replanned_from_failure={failure_context}")
        rationale = " ; ".join(rationale_parts) + "."
        verification_checks = [
            VerificationCriterion(name="intent_alignment", description="Output must address the mission intent."),
            VerificationCriterion(name="plan_completion", description="Every selected plan step must produce an output."),
            VerificationCriterion(name="expected_outcome", description="Execution output must satisfy the selected candidate expected outcome."),
            VerificationCriterion(name="strategy_consistency", description="Reflection must acknowledge the selected strategy and emitted plan."),
        ]
        return Plan(
            steps=list(selected_candidate.steps),
            intent=base_plan.intent,
            entities=base_plan.entities,
            metadata=metadata,
            candidates=candidates,
            selected_strategy=selected_candidate.strategy_name,
            rationale=rationale,
            fallback_steps=list(selected_candidate.fallback_steps),
            verification_checks=verification_checks,
            replan_count=replan_count,
        )

    def record_execution_feedback(self, *, strategy_name: str, mission_type: str, success: bool, latency_ms: float) -> None:
        evidence_weight = max(0.1, 1.5 if success else 0.5)
        if latency_ms and latency_ms < 500:
            evidence_weight += 0.25
        self._strategy_history.append(
            StrategyOutcomeRecord(
                strategy_name=strategy_name,
                mission_type=mission_type,
                success=success,
                latency_ms=latency_ms,
                recorded_at=time(),
                evidence_weight=evidence_weight,
            )
        )

    def _build_candidates(
        self,
        *,
        base_steps: list[str],
        heuristic_names: list[str],
        heuristic_payload: dict[str, object],
        mission_type: str,
        excluded_strategies: set[str],
        failure_context: list[str],
    ) -> list[PlanCandidate]:
        candidates: list[PlanCandidate] = []
        base_candidates = [
            PlanCandidate(
                strategy_name="baseline_linear",
                steps=list(base_steps),
                rationale="Direct baseline plan emitted by the base planner.",
                score=self._strategy_score("baseline_linear", mission_type, 0.55),
                expected_outcome="baseline_completion",
                fallback_steps=["fallback_respond"],
            ),
            PlanCandidate(
                strategy_name="comparative_heuristic",
                steps=(["decompose_problem"] if "divide_and_conquer" in heuristic_payload and len(base_steps) >= 2 else []) + ["compare_strategies"] + list(base_steps),
                rationale=f"Compared heuristic strategies: {', '.join(heuristic_names)}",
                score=self._strategy_score("comparative_heuristic", mission_type, 0.82 if len(base_steps) > 1 else 0.72),
                expected_outcome="verified_completion",
                fallback_steps=["fallback_verify", "fallback_respond"],
            ) if heuristic_names else None,
            PlanCandidate(
                strategy_name="iterative_fallback",
                steps=["attempt_primary_path"] + list(base_steps),
                rationale="Keeps a recovery branch if the first execution path fails.",
                score=self._strategy_score("iterative_fallback", mission_type, 0.7 + (0.1 if failure_context else 0.0)),
                expected_outcome="recovered_completion",
                fallback_steps=["replan_from_failure", "fallback_respond"],
            ) if len(base_steps) > 1 else None,
        ]
        for candidate in base_candidates:
            if candidate is None or candidate.strategy_name in excluded_strategies:
                continue
            candidates.append(candidate)
        return candidates or [
            PlanCandidate(
                strategy_name="fallback_only",
                steps=["fallback_respond"],
                rationale="All preferred strategies were excluded; fallback selected.",
                score=0.4,
                expected_outcome="fallback_completion",
                fallback_steps=["fallback_respond"],
            )
        ]

    def _strategy_score(self, strategy_name: str, mission_type: str, base_score: float) -> float:
        relevant = [item for item in self._strategy_history if item.strategy_name == strategy_name and item.mission_type == mission_type]
        if not relevant:
            return round(base_score, 3)
        total_weight = sum(item.evidence_weight for item in relevant)
        success_weight = sum(item.evidence_weight for item in relevant if item.success)
        avg_latency = sum(item.latency_ms for item in relevant) / len(relevant)
        success_bonus = (success_weight / total_weight) * 0.2 if total_weight else 0.0
        latency_penalty = min(0.15, avg_latency / 10000)
        recency_bonus = min(0.1, len(relevant) * 0.02)
        return round(base_score + success_bonus + recency_bonus - latency_penalty, 3)

    def _evidence_summary(self, mission_type: str) -> dict[str, float]:
        relevant = [item for item in self._strategy_history if item.mission_type == mission_type]
        if not relevant:
            return {"count": 0.0, "success_rate": 0.0, "avg_latency_ms": 0.0}
        success_rate = sum(1 for item in relevant if item.success) / len(relevant)
        avg_latency = sum(item.latency_ms for item in relevant) / len(relevant)
        return {
            "count": float(len(relevant)),
            "success_rate": round(success_rate, 2),
            "avg_latency_ms": round(avg_latency, 2),
        }
