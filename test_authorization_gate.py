from assistant.authorization.role_models import UserRole
from assistant.supervisor.authorization_gate import AuthorizationGate
from assistant.supervisor.execution_policy import ExecutionPolicyResolver
from assistant.supervisor.mission_classifier import MissionClassifier
from assistant.supervisor.request_normalizer import RequestNormalizer


def test_authorization_gate():

    normalizer = RequestNormalizer()
    classifier = MissionClassifier()
    resolver = ExecutionPolicyResolver()
    gate = AuthorizationGate()

    context = normalizer.normalize(
        raw_text="hola",
        user_id="christian",
        user_role=UserRole.ADMIN_OWNER,
        session_id="s1",
    )

    classifier.classify(context)
    resolver.resolve(context)
    gate.evaluate(context)

    assert context.authorization_decision is not None
    assert context.authorization_decision.allowed is True
