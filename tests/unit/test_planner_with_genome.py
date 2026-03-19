from assistant.planning.planner import GenomeAwarePlanner, Plan, Planner


class BasePlanner(Planner):
    def plan(self, intent, entities):
        return Plan(
            steps=["search", "summarize"],
            intent=intent,
            entities=entities,
        )


def test_genome_aware_planner_enriches_metadata():
    planner = GenomeAwarePlanner(base_planner=BasePlanner())

    plan = planner.plan("document", {"raw_text": "resume este pdf"})

    assert isinstance(plan, Plan)
    assert "genome_id" in plan.metadata
    assert "heuristics" in plan.metadata
