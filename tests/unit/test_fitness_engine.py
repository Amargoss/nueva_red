from assistant.learning.experiment_evaluator import ExperimentEvaluation
from assistant.learning.experiment_runner import ExperimentResult
from assistant.learning.fitness_engine import FitnessEngine
from assistant.skills.marketplace.candidate_models import SkillCandidate


def test_fitness_engine_scores_candidate():
    engine = FitnessEngine()

    candidate = SkillCandidate(
        candidate_id="cand-1",
        name="document_summary_candidate",
        description="Candidate skill",
        source_hypothesis_id="h-1",
        source_genome_id="g-1",
        intended_problem="Repeated summaries",
        expected_benefit="Less manual work",
        implementation_kind="workflow_skill",
        tool_chain=["pdf_reader", "summary_tool"],
        plan_steps=["search", "summarize"],
        heuristic_basis=["search_and_verify"],
    )

    result = ExperimentResult(
        experiment_id="exp-1",
        hypothesis_id="h-1",
        strategy="compare_original_plan_vs_compacted_plan",
        success=True,
        baseline_score=0.40,
        candidate_score=0.56,
        delta=0.16,
        duration_ms=12.0,
    )

    evaluation = ExperimentEvaluation(
        experiment_id="exp-1",
        verdict="confirmed",
        summary="Mejora suficiente",
        accepted=True,
    )

    fitness = engine.score(
        candidate=candidate,
        experiment_result=result,
        evaluation=evaluation,
        confidence=0.82,
        repeat_count=3,
    )

    assert fitness.overall_score > 0.5
    assert fitness.stability_component > 0.5
