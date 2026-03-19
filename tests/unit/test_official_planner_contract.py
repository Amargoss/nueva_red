from assistant.planning.mock_planner_provider import MockPlanner
from assistant.planning.planner import LegacyPlanningAdapter, Plan


class LegacyPlanner:
    def plan(self, intent, entities):
        return ["legacy-step-1", "legacy-step-2"]


def test_mock_planner_returns_official_plan():
    planner = MockPlanner()
    plan = planner.plan("home_control", {"room": "kitchen"})

    assert isinstance(plan, Plan)
    assert plan.intent == "home_control"
    assert "dispatch_home_action" in plan.steps


def test_legacy_adapter_normalizes_legacy_output():
    planner = LegacyPlanningAdapter(LegacyPlanner())
    plan = planner.plan("conversation", {})

    assert isinstance(plan, Plan)
    assert plan.steps == ["legacy-step-1", "legacy-step-2"]
