from assistant.learning.experiment_evaluator import ExperimentEvaluator
from assistant.learning.experiment_runner import ExperimentResult


def test_experiment_evaluator_confirms_good_delta():
    evaluator = ExperimentEvaluator(acceptance_delta=0.03)

    result = ExperimentResult(
        experiment_id="exp-1",
        hypothesis_id="h-1",
        strategy="x",
        success=True,
        baseline_score=0.4,
        candidate_score=0.5,
        delta=0.1,
        duration_ms=10.0,
    )

    evaluation = evaluator.evaluate(result)
    assert evaluation.verdict == "confirmed"
    assert evaluation.accepted is True


def test_experiment_evaluator_marks_inconclusive_small_delta():
    evaluator = ExperimentEvaluator(acceptance_delta=0.03, inconclusive_delta=0.01)

    result = ExperimentResult(
        experiment_id="exp-2",
        hypothesis_id="h-2",
        strategy="x",
        success=False,
        baseline_score=0.4,
        candidate_score=0.405,
        delta=0.005,
        duration_ms=10.0,
    )

    evaluation = evaluator.evaluate(result)
    assert evaluation.verdict == "inconclusive"
