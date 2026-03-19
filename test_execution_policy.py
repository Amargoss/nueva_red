from assistant.authorization.role_models import UserRole
from assistant.supervisor.execution_policy import ExecutionPolicyResolver
from assistant.supervisor.mission_classifier import MissionClassifier
from assistant.supervisor.request_normalizer import RequestNormalizer


def test_policy_creation():

    normalizer = RequestNormalizer()
    classifier = MissionClassifier()
    resolver = ExecutionPolicyResolver()

    context = normalizer.normalize(
        raw_text="buscar datos",
        user_id="test",
        user_role=UserRole.USER,
        session_id="s1",
    )

    classifier.classify(context)
    resolver.resolve(context)

    assert context.policy is not None
    assert context.policy.mission_type.value == "research"
