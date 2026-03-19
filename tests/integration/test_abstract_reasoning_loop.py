from assistant.genome.task_genome import TaskGenome
from assistant.learning.abstract_reasoning_loop import AbstractReasoningLoop
from assistant.learning.experiment_evaluator import ExperimentEvaluation
from assistant.learning.experiment_runner import ExperimentResult
from assistant.learning.hypothesis_models import Hypothesis


def test_abstract_reasoning_loop_builds_theories_and_principles():
    loop = AbstractReasoningLoop()

    genome = TaskGenome(
        genome_id="g-1",
        mission_type="document_reasoning",
        input_text="resume este pdf",
        intent="document",
        entities={},
        constraints={},
        plan_steps=["search", "summarize"],
        tool_chain=["pdf_reader", "summary_tool"],
        suggested_heuristics=["search_and_verify", "compare_candidates"],
        expected_outcome="successful_resolution",
    )

    hypotheses = [
        Hypothesis(
            hypothesis_id="h-1",
            question_id="q-1",
            title="Compactar plan",
            claim="Reducir pasos mejora el rendimiento",
            expected_effect="Menor latencia",
            confidence=0.8,
            test_strategy="compare_original_plan_vs_compacted_plan",
        )
    ]

    experiment_results = [
        ExperimentResult(
            experiment_id="exp-1",
            hypothesis_id="h-1",
            strategy="compare_original_plan_vs_compacted_plan",
            success=True,
            baseline_score=0.4,
            candidate_score=0.58,
            delta=0.18,
            duration_ms=10.0,
        )
    ]

    evaluations = [
        ExperimentEvaluation(
            experiment_id="exp-1",
            verdict="confirmed",
            summary="Mejora suficiente",
            accepted=True,
        )
    ]

    result = loop.run(
        genome=genome,
        hypotheses=hypotheses,
        experiment_results=experiment_results,
        evaluations=evaluations,
    )

    assert len(result.theories) == 1
    assert len(result.inquiries) >= 1
    assert len(result.principles) >= 1
    assert len(result.validations) == 1
