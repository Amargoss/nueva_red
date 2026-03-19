from assistant.curiosity.curiosity_engine import CuriosityEngine
from assistant.memory.experiment_memory import ExperimentMemory
from assistant.memory.hypothesis_memory import HypothesisMemory
from assistant.learning.experience_models import ExperienceRecord


def test_curiosity_engine_persists_hypotheses_and_experiments():
    experiment_memory = ExperimentMemory()
    hypothesis_memory = HypothesisMemory()

    engine = CuriosityEngine(
        experiment_memory=experiment_memory,
        hypothesis_memory=hypothesis_memory,
    )

    records = [
        ExperienceRecord(
            record_id="r1",
            input_text="busca documento x",
            intent="document",
            entities={},
            plan_steps=["search", "summarize"],
            action_result={"success": False, "used_tools": ["search_tool", "summary_tool"]},
            response_text="fallo",
            success=False,
            latency_ms=2100,
        ),
        ExperienceRecord(
            record_id="r2",
            input_text="busca documento x",
            intent="document",
            entities={},
            plan_steps=["search", "summarize"],
            action_result={"success": False, "used_tools": ["search_tool", "summary_tool"]},
            response_text="fallo",
            success=False,
            latency_ms=2200,
        ),
        ExperienceRecord(
            record_id="r3",
            input_text="busca documento x",
            intent="document",
            entities={},
            plan_steps=["search", "summarize"],
            action_result={"success": False, "used_tools": ["search_tool", "summary_tool"]},
            response_text="fallo",
            success=False,
            latency_ms=2300,
        ),
    ]

    cycle = engine.investigate(records)

    assert len(cycle.hypotheses) > 0
    assert len(cycle.experiments) > 0
    assert len(cycle.evaluations) > 0
    assert len(cycle.insights) > 0

    assert hypothesis_memory.latest() is not None
    assert experiment_memory.latest() is not None
