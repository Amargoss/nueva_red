from assistant.learning.experiment_evaluator import ExperimentEvaluation
from assistant.learning.theory_engine import Theory
from assistant.learning.theory_validator import TheoryValidator


def test_theory_validator_strengthens_theory_with_confirmed_evidence():
    validator = TheoryValidator()

    theory = Theory(
        theory_id="t-1",
        title="Plan theory",
        statement="Reducir pasos ayuda",
        scope="plan_optimization",
        supporting_hypothesis_ids=["h-1"],
        supporting_experiment_ids=["exp-1"],
        confidence=0.7,
    )

    evaluations = [
        ExperimentEvaluation(
            experiment_id="exp-2",
            verdict="confirmed",
            summary="ok",
            accepted=True,
        )
    ]

    result = validator.validate(theory=theory, evaluations=evaluations)

    assert result.verdict == "strengthened"
    assert result.updated_confidence > 0.7
