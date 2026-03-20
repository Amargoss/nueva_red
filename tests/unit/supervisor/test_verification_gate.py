from assistant.authorization.role_models import UserRole
from assistant.supervisor.agent_executor import AgentExecutor
from assistant.supervisor.execution_policy import ExecutionPolicyResolver
from assistant.supervisor.mission_classifier import MissionClassifier
from assistant.supervisor.planner import MissionPlanner
from assistant.supervisor.reflection_gate import ReflectionGate
from assistant.supervisor.request_normalizer import RequestNormalizer
from assistant.supervisor.task_delegator import TaskDelegator
from assistant.supervisor.verification_gate import VerificationGate


def test_verification_gate_checks_completeness() -> None:
    normalizer = RequestNormalizer()
    classifier = MissionClassifier()
    resolver = ExecutionPolicyResolver()
    planner = MissionPlanner()
    delegator = TaskDelegator()
    executor = AgentExecutor()
    reflector = ReflectionGate()
    verifier = VerificationGate()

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
    verifier.verify(context)

    assert context.verification_result is not None
    assert context.verification_result.passed is True
    assert "verification.completed" in context.audit_log


def test_verification_gate_detects_missing_strategy_consistency() -> None:
    normalizer = RequestNormalizer()
    classifier = MissionClassifier()
    resolver = ExecutionPolicyResolver()
    planner = MissionPlanner()
    delegator = TaskDelegator()
    executor = AgentExecutor()
    verifier = VerificationGate()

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
    context.reflection_result = type("Reflection", (), {"passed": True, "notes": ["reflection_for:research"]})()

    verifier.verify(context)

    assert context.verification_result is not None
    assert context.verification_result.passed is False
    assert "strategy_consistency" in context.verification_result.missing_requirements
