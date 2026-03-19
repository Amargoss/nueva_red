from assistant.learning.experiment_evaluator import ExperimentEvaluation
from assistant.learning.experiment_runner import ExperimentResult
from assistant.learning.hypothesis_models import Hypothesis
from assistant.learning.reflection_engine import ReflectionEngine


def test_reflection_engine_generates_insights():
    engine = ReflectionEngine()

    hypothesis = Hypothesis(
        hypothesis_id="h-1",
        question_id="q-1",
        title="Compactar plan",
        claim="menor plan mejora",
        expected_effect="mejor rendimiento",
        confidence=0.8,
        test_strategy="compare_original_plan_vs_compacted_plan",
    )

    result = ExperimentResult(
        experiment_id="exp-1",
        hypothesis_id="h-1",
        strategy="compare_original_plan_vs_compacted_plan",
        success=True,
        baseline_score=0.4,
        candidate_score=0.55,
        delta=0.15,
        duration_ms=11.0,
    )

    evaluation = ExperimentEvaluation(
        experiment_id="exp-1",
        verdict="confirmed",
        summary="mejora suficiente",
        accepted=True,
    )

    insights = engine.reflect_on_experiment(
        hypothesis=hypothesis,
        result=result,
        evaluation=evaluation,
    )

    assert len(insights) >= 2
    assert any(insight.insight_type == "confirmed_hypothesis" for insight in insights)
    assert any(insight.insight_type == "strong_gain" for insight in insights)
