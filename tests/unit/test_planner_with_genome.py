from assistant.planning.planner import GenomeAwarePlanner, Plan, Planner


class BasePlanner(Planner):
    def plan(self, intent, entities):
        return Plan(
            steps=["search", "summarize"],
            intent=intent,
            entities=entities,
        )


def test_genome_aware_planner_enriches_metadata_and_rationale():
    planner = GenomeAwarePlanner(base_planner=BasePlanner())

    plan = planner.plan("document", {"raw_text": "resume este pdf"})

    assert isinstance(plan, Plan)
    assert "genome_id" in plan.metadata
    assert "heuristics" in plan.metadata
    assert plan.selected_strategy
    assert plan.rationale
    assert len(plan.candidates) >= 2


def test_genome_aware_planner_uses_execution_feedback_in_metadata():
    planner = GenomeAwarePlanner(base_planner=BasePlanner())
    planner.record_execution_feedback(
        strategy_name="comparative_heuristic",
        mission_type="document",
        success=True,
        latency_ms=320,
    )

    plan = planner.plan("document", {"raw_text": "resume este pdf"})

    assert plan.metadata["historical_evidence_count"] == 1.0
    assert plan.metadata["historical_success_rate"] == 1.0
    assert "historical_success_rate=1.0" in plan.rationale
