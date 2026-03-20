from assistant.authorization.role_models import UserRole
from assistant.supervisor.authorization_gate import AuthorizationGate
from assistant.supervisor.execution_policy import ExecutionPolicyResolver
from assistant.supervisor.mission_classifier import MissionClassifier
from assistant.supervisor.request_normalizer import RequestNormalizer


def test_authorization_gate_blocks_sensitive_operation_without_approval() -> None:
    normalizer = RequestNormalizer()
    classifier = MissionClassifier()
    resolver = ExecutionPolicyResolver()
    gate = AuthorizationGate()

    context = normalizer.normalize(
        raw_text="codigo para modificar sistema",
        user_id="test",
        user_role=UserRole.USER,
        session_id="s1",
        approval_granted=False,
    )

    classifier.classify(context)
    resolver.resolve(context)
    gate.evaluate(context)

    assert context.authorization_decision is not None
    assert context.authorization_decision.allowed is True
    assert context.requires_confirmation is True
    assert "authorization.checked" in context.audit_log
