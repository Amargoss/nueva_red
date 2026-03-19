from assistant.learning.experience_models import ExperienceRecord
from assistant.learning.experiment_runner import ExperimentRunner
from assistant.learning.hypothesis_models import Hypothesis


def test_experiment_runner_produces_result():
    runner = ExperimentRunner()

    hypothesis = Hypothesis(
        hypothesis_id="h-1",
        question_id="q-1",
        title="Compactar plan",
        claim="Puede mejorarse",
        expected_effect="Menor latencia",
        confidence=0.8,
        test_strategy="compare_original_plan_vs_compacted_plan",
    )

    records = [
        ExperienceRecord(
            record_id="r1",
            input_text="resume pdf",
            intent="document",
            entities={},
            plan_steps=["search", "summarize"],
            action_result={"success": True},
            response_text="ok",
            success=True,
            latency_ms=1000,
        ),
        ExperienceRecord(
            record_id="r2",
            input_text="resume pdf",
            intent="document",
            entities={},
            plan_steps=["search", "summarize"],
            action_result={"success": True},
            response_text="ok",
            success=True,
            latency_ms=1200,
        ),
    ]

    result = runner.run(hypothesis=hypothesis, records=records)

    assert result.hypothesis_id == "h-1"
    assert result.duration_ms >= 0
    assert isinstance(result.delta, float)
