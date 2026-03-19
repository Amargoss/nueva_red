from assistant.learning.experiment_evaluator import ExperimentEvaluation
from assistant.learning.experiment_runner import ExperimentResult
from assistant.learning.hypothesis_models import Hypothesis
from assistant.learning.theory_engine import TheoryEngine


def test_theory_engine_builds_theory_from_confirmed_hypothesis():
    engine = TheoryEngine()

    hypothesis = Hypothesis(
        hypothesis_id="h-1",
        question_id="q-1",
        title="Compactar plan",
        claim="Reducir pasos mejora la ejecución",
        expected_effect="Menor latencia",
        confidence=0.8,
        test_strategy="compare_original_plan_vs_compacted_plan",
    )

    result = ExperimentResult(
        experiment_id="exp-1",
        hypothesis_id="h-1",
        strategy="compare_original_plan_vs_compacted_plan",
        success=True,
        baseline_score=0.4,
        candidate_score=0.6,
        delta=0.2,
        duration_ms=12.0,
    )

    evaluation = ExperimentEvaluation(
        experiment_id="exp-1",
        verdict="confirmed",
        summary="Mejora suficiente",
        accepted=True,
    )

    theories = engine.build(
        hypotheses=[hypothesis],
        experiment_results=[result],
        evaluations=[evaluation],
    )

    assert len(theories) == 1
    assert theories[0].scope == "plan_optimization"
    assert theories[0].confidence > 0.7
