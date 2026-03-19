from assistant.learning.experiment_runner import ExperimentResult
from assistant.memory.experiment_memory import ExperimentMemory


def test_experiment_memory_stores_and_summarizes_results():
    memory = ExperimentMemory()

    memory.add(
        ExperimentResult(
            experiment_id="exp-1",
            hypothesis_id="h-1",
            strategy="compare_original_plan_vs_compacted_plan",
            success=True,
            baseline_score=0.4,
            candidate_score=0.52,
            delta=0.12,
            duration_ms=12.5,
        )
    )
    memory.add(
        ExperimentResult(
            experiment_id="exp-2",
            hypothesis_id="h-1",
            strategy="compare_original_plan_vs_compacted_plan",
            success=False,
            baseline_score=0.4,
            candidate_score=0.38,
            delta=-0.02,
            duration_ms=11.0,
        )
    )

    summary = memory.summary()

    assert summary["total_experiments"] == 2
    assert summary["successful_experiments"] == 1
    assert memory.latest() is not None
    assert len(memory.by_hypothesis("h-1")) == 2
