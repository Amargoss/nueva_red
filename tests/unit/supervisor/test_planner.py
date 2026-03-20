from assistant.authorization.role_models import UserRole
from assistant.supervisor.execution_policy import ExecutionPolicyResolver
from assistant.supervisor.mission_classifier import MissionClassifier
from assistant.supervisor.planner import MissionPlanner
from assistant.supervisor.request_normalizer import RequestNormalizer


def test_planner_generates_multi_step_comparative_plan() -> None:
    normalizer = RequestNormalizer()
    classifier = MissionClassifier()
    resolver = ExecutionPolicyResolver()
    planner = MissionPlanner()

    context = normalizer.normalize(
        raw_text="buscar clima",
        user_id="test",
        user_role=UserRole.USER,
        session_id="s1",
    )

    classifier.classify(context)
    resolver.resolve(context)
    planner.build_plan(context)

    assert len(context.plan_steps) >= 2
    assert "planner.plan_created" in context.audit_log
    assert any(entry.event == "planner.plan_created" and entry.details["selected_strategy"] for entry in context.audit_entries)


def test_planner_replans_when_execution_failed() -> None:
    normalizer = RequestNormalizer()
    classifier = MissionClassifier()
    resolver = ExecutionPolicyResolver()
    planner = MissionPlanner()

    context = normalizer.normalize(
        raw_text="buscar clima",
        user_id="test",
        user_role=UserRole.USER,
        session_id="s1",
    )
    classifier.classify(context)
    resolver.resolve(context)
    planner.build_plan(context)
    context.task_results = [
        type("TaskResult", (), {"success": False, "payload": {"step_id": 1}})(),
    ]

    replanned = planner.replan_if_needed(context)

    assert replanned is True
    assert "planner.replanned" in context.audit_log
    assert context.plan_metadata["replan_count"] == 1
    assert context.plan_metadata["selected_strategy"] != ""


def test_planner_replan_excludes_failed_strategy() -> None:
    normalizer = RequestNormalizer()
    classifier = MissionClassifier()
    resolver = ExecutionPolicyResolver()
    planner = MissionPlanner()

    context = normalizer.normalize(
        raw_text="buscar clima",
        user_id="test",
        user_role=UserRole.USER,
        session_id="s1",
    )
    classifier.classify(context)
    resolver.resolve(context)
    planner.build_plan(context)
    first_strategy = context.plan_metadata["selected_strategy"]
    context.task_results = [
        type("TaskResult", (), {"success": False, "payload": {"step_id": 1}})(),
    ]

    replanned = planner.replan_if_needed(context)

    assert replanned is True
    assert context.plan_metadata["selected_strategy"] != first_strategy
