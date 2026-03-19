from assistant.learning.experiment_evaluator import ExperimentEvaluation
from assistant.learning.experiment_runner import ExperimentResult
from assistant.skills.marketplace.candidate_manager import CandidateManager
from assistant.skills.marketplace.candidate_models import SkillCandidate


def test_candidate_management_cycle_promotes_good_candidate():
    manager = CandidateManager()

    candidate = SkillCandidate(
        candidate_id="cand-1",
        name="summary_candidate",
        description="Candidate skill",
        source_hypothesis_id="h-1",
        source_genome_id="g-1",
        intended_problem="Repeated summaries",
        expected_benefit="Optimization",
        implementation_kind="workflow_skill",
        tool_chain=["pdf_reader", "summary_tool"],
        plan_steps=["search", "summarize"],
        heuristic_basis=["search_and_verify"],
    )

    experiment_result = ExperimentResult(
        experiment_id="exp-1",
        hypothesis_id="h-1",
        strategy="compare_original_plan_vs_compacted_plan",
        success=True,
        baseline_score=0.40,
        candidate_score=0.58,
        delta=0.18,
        duration_ms=10.0,
    )

    evaluation = ExperimentEvaluation(
        experiment_id="exp-1",
        verdict="confirmed",
        summary="Mejora suficiente",
        accepted=True,
    )

    result = manager.evaluate_and_promote(
        candidate=candidate,
        experiment_result=experiment_result,
        evaluation=evaluation,
        confidence=0.85,
        repeat_count=3,
    )

    assert result.fitness.overall_score > 0.55
    assert result.promotion is not None
    assert result.promotion.success is True
