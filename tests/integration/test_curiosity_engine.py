from assistant.curiosity.curiosity_engine import CuriosityEngine
from assistant.learning.experience_models import ExperienceRecord


def test_curiosity_engine_runs_full_cycle():
    engine = CuriosityEngine()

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
            latency_ms=1800,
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
            latency_ms=1900,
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
            latency_ms=2100,
        ),
    ]

    cycle = engine.investigate(records)

    assert len(cycle.patterns) > 0
    assert len(cycle.questions) > 0
    assert len(cycle.hypotheses) > 0
    assert len(cycle.experiments) == len(cycle.hypotheses)
    assert len(cycle.evaluations) == len(cycle.hypotheses)
