from __future__ import annotations

from dataclasses import dataclass

from assistant.learning.experiment_evaluator import ExperimentEvaluation
from assistant.learning.experiment_runner import ExperimentResult
from assistant.learning.fitness_engine import FitnessBreakdown, FitnessEngine
from assistant.skills.marketplace.candidate_models import SkillCandidate
from assistant.skills.marketplace.promotion_pipeline import PromotionPipeline, PromotionResult
from assistant.skills.marketplace.rollback_manager import RollbackManager, RollbackResult
from assistant.skills.marketplace.version_store import VersionStore


@dataclass(slots=True)
class CandidateManagementResult:
    fitness: FitnessBreakdown
    promotion: PromotionResult | None
    rollback: RollbackResult | None


class CandidateManager:
    def __init__(
        self,
        *,
        fitness_engine: FitnessEngine | None = None,
        version_store: VersionStore | None = None,
    ) -> None:
        self.fitness_engine = fitness_engine or FitnessEngine()
        self.version_store = version_store or VersionStore()
        self.promotion_pipeline = PromotionPipeline(self.version_store)
        self.rollback_manager = RollbackManager(self.version_store)

    def evaluate_and_promote(
        self,
        *,
        candidate: SkillCandidate,
        experiment_result: ExperimentResult,
        evaluation: ExperimentEvaluation,
        confidence: float,
        repeat_count: int,
    ) -> CandidateManagementResult:
        fitness = self.fitness_engine.score(
            candidate=candidate,
            experiment_result=experiment_result,
            evaluation=evaluation,
            confidence=confidence,
            repeat_count=repeat_count,
        )

        promotion = None
        rollback = None

        if evaluation.verdict == "confirmed" and fitness.overall_score >= 0.55:
            promotion = self.promotion_pipeline.promote(candidate, "experimental")
        elif evaluation.verdict == "rejected":
            rollback = RollbackResult(
                candidate_id=candidate.candidate_id,
                rolled_back_to=None,
                success=False,
                message="La candidate capability fue rechazada antes de promoción.",
            )

        latest = self.version_store.latest_for_candidate(candidate.candidate_id)
        if latest is not None:
            latest.fitness_score = fitness.overall_score

        return CandidateManagementResult(
            fitness=fitness,
            promotion=promotion,
            rollback=rollback,
        )
