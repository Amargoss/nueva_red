from assistant.authorization.role_models import UserRole
from assistant.supervisor.agent_executor import AgentExecutor
from assistant.supervisor.planner import MissionPlanner
from assistant.supervisor.task_delegator import TaskDelegator
from assistant.supervisor.execution_policy import ExecutionPolicyResolver
from assistant.supervisor.mission_classifier import MissionClassifier
from assistant.supervisor.reflection_gate import ReflectionGate
from assistant.supervisor.request_normalizer import RequestNormalizer


def test_reflection():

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
