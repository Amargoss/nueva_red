from assistant.authorization.role_models import UserRole
from assistant.supervisor.agent_executor import AgentExecutor
from assistant.supervisor.execution_policy import ExecutionPolicyResolver
from assistant.supervisor.mission_classifier import MissionClassifier
from assistant.supervisor.planner import MissionPlanner
from assistant.supervisor.request_normalizer import RequestNormalizer
from assistant.supervisor.task_delegator import TaskDelegator


def test_agent_execution() -> None:
    normalizer = RequestNormalizer()
    classifier = MissionClassifier()
    resolver = ExecutionPolicyResolver()
    planner = MissionPlanner()
    delegator = TaskDelegator()
    executor = AgentExecutor()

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

    assert len(context.task_results) > 0
    assert "agents.executed" in context.audit_log
    assert any(result.payload.get("structured_result") for result in context.task_results if result.success)


def test_agent_execution_isolates_single_agent_failure() -> None:
    normalizer = RequestNormalizer()
    classifier = MissionClassifier()
    resolver = ExecutionPolicyResolver()
    planner = MissionPlanner()
    delegator = TaskDelegator()
    executor = AgentExecutor()

    context = normalizer.normalize(
        raw_text="buscar clima en medellin",
        user_id="test",
        user_role=UserRole.USER,
        session_id="s1",
    )

    classifier.classify(context)
    resolver.resolve(context)
    planner.build_plan(context)
    delegator.delegate(context)
    context.agent_tasks[0].metadata["force_fail"] = True
    executor.execute(context)

    assert any(not result.success for result in context.task_results)
    assert any(result.success for result in context.task_results)
    assert any(entry.event == "agent.executed" for entry in context.audit_entries)
