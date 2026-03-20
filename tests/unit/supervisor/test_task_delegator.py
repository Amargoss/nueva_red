from assistant.authorization.role_models import UserRole
from assistant.agents.contracts import AgentCapability
from assistant.supervisor.execution_policy import ExecutionPolicyResolver
from assistant.supervisor.mission_classifier import MissionClassifier
from assistant.supervisor.planner import MissionPlanner
from assistant.supervisor.request_normalizer import RequestNormalizer
from assistant.supervisor.task_delegator import TaskDelegator


def test_task_delegation() -> None:
    normalizer = RequestNormalizer()
    classifier = MissionClassifier()
    resolver = ExecutionPolicyResolver()
    planner = MissionPlanner()
    delegator = TaskDelegator()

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

    assert len(context.agent_tasks) > 0
    assert "tasks.delegated" in context.audit_log
    assert all(task.role for task in context.agent_tasks)


def test_task_delegation_routes_research_across_multiple_agents() -> None:
    normalizer = RequestNormalizer()
    classifier = MissionClassifier()
    resolver = ExecutionPolicyResolver()
    planner = MissionPlanner()
    delegator = TaskDelegator()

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

    routed_agents = {task.agent_id for task in context.agent_tasks}
    assert "research_agent" in routed_agents
    assert "conversation_agent" in routed_agents


def test_task_delegation_uses_capability_catalog_instead_of_hardcoded_rules() -> None:
    normalizer = RequestNormalizer()
    classifier = MissionClassifier()
    resolver = ExecutionPolicyResolver()
    planner = MissionPlanner()
    delegator = TaskDelegator(
        capability_catalog={
            "custom_research_agent": (
                AgentCapability(
                    role="custom_researcher",
                    mission_types=("research",),
                    task_keywords=("compare", "respond"),
                    expected_outputs=("verified_completion",),
                ),
            ),
            "conversation_agent": (
                AgentCapability(
                    role="synthesizer",
                    mission_types=("research",),
                    task_keywords=("summarize",),
                ),
            ),
        }
    )

    context = normalizer.normalize(
        raw_text="buscar clima en medellin",
        user_id="test",
        user_role=UserRole.USER,
        session_id="s1",
    )
    classifier.classify(context)
    resolver.resolve(context)
    context.policy = type(
        "Policy",
        (),
        {"selected_agents": ["custom_research_agent", "conversation_agent"], "allowed_tools": ["web_search"]},
    )()
    planner.build_plan(context)
    delegator.delegate(context)

    assert any(task.agent_id == "custom_research_agent" for task in context.agent_tasks)
