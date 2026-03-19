from assistant.learning.experience_models import ExperienceRecord
from assistant.learning.experiment_evaluator import ExperimentEvaluation
from assistant.learning.reward_engine import RewardEngine


def test_reward_engine_scores_experience_with_composite_reward():
    engine = RewardEngine()

    record = ExperienceRecord(
        record_id="r-1",
        input_text="resume pdf",
        intent="document",
        entities={},
        plan_steps=["search", "summarize"],
        action_result={"success": True},
        response_text="ok",
        success=True,
        latency_ms=450,
    )

    reward = engine.score_experience(record)

    assert reward.total_reward > 0
    assert reward.success_component == 1.0


def test_reward_engine_scores_confirmed_experiment():
    engine = RewardEngine()

    evaluation = ExperimentEvaluation(
        experiment_id="exp-1",
        verdict="confirmed",
        summary="mejora suficiente",
        accepted=True,
    )

    reward = engine.score_experiment(evaluation, delta=0.08)

    assert reward.total_reward > 1.0
    assert reward.experiment_component > 1.0
