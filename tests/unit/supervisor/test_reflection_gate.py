from assistant.authorization.role_models import UserRole
from assistant.orchestration.execution_context import AgentTaskResult
from assistant.supervisor.agent_executor import AgentExecutor
from assistant.supervisor.execution_policy import ExecutionPolicyResolver
from assistant.supervisor.mission_classifier import MissionClassifier
from assistant.supervisor.planner import MissionPlanner
from assistant.supervisor.reflection_gate import ReflectionGate
from assistant.supervisor.task_delegator import TaskDelegator
from assistant.supervisor.request_normalizer import RequestNormalizer


def test_reflection_runs_when_policy_requires_it() -> None:
    normalizer = RequestNormalizer()
    classifier = MissionClassifier()
    resolver = ExecutionPolicyResolver()
    planner = MissionPlanner()
    delegator = TaskDelegator()
    executor = AgentExecutor()
    reflector = ReflectionGate()

    context = normalizer.normalize(
        raw_text="buscar clima",
        user_id="test",
        user_role=UserRole.USER,
        session_id="s1",
    )

    classifier.classify(context)
    resolver.resolve(context)
    planner.build_plan(context)
    delegator.delegate(context)
    executor.execute(context)
    reflector.review(context)

    assert context.reflection_result is not None
    assert "reflection.completed" in context.audit_log
    assert any("reflection_for:research" in note for note in context.reflection_result.notes)
    assert any("strategy:" in note for note in context.reflection_result.notes)
    assert any("partial_outputs:" in note for note in context.reflection_result.notes)


def test_reflection_is_skipped_when_policy_disables_it() -> None:
    normalizer = RequestNormalizer()
    classifier = MissionClassifier()
    resolver = ExecutionPolicyResolver()
    planner = MissionPlanner()
    delegator = TaskDelegator()
    executor = AgentExecutor()
    reflector = ReflectionGate()

    context = normalizer.normalize(
        raw_text="hola",
        user_id="test",
        user_role=UserRole.USER,
        session_id="s1",
    )

    classifier.classify(context)
    resolver.resolve(context)
    planner.build_plan(context)
    delegator.delegate(context)
    executor.execute(context)
    reflector.review(context)

    assert context.reflection_result is not None
    assert context.reflection_result.notes == ["Reflection skipped by policy"]
    assert "reflection.skipped" in context.audit_log


def test_reflection_fails_when_partial_outputs_do_not_cover_plan() -> None:
    normalizer = RequestNormalizer()
    classifier = MissionClassifier()
    resolver = ExecutionPolicyResolver()
    planner = MissionPlanner()
    delegator = TaskDelegator()
    reflector = ReflectionGate()

    context = normalizer.normalize(
        raw_text="buscar clima",
        user_id="test",
        user_role=UserRole.USER,
        session_id="s1",
    )

    classifier.classify(context)
    resolver.resolve(context)
    planner.build_plan(context)
    delegator.delegate(context)
    context.task_results = [
        AgentTaskResult(
            task_id="t1",
            agent_id=context.agent_tasks[0].agent_id,
            role=context.agent_tasks[0].role,
            success=True,
            content="partial result without full coverage",
            payload={"step_id": 1},
        )
    ]
    reflector.review(context)

    assert context.reflection_result is not None
    assert context.reflection_result.passed is False
    assert "partial_output_gap" in context.reflection_result.notes
