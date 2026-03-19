from assistant.authorization.role_models import UserRole
from assistant.supervisor.mission_classifier import MissionClassifier
from assistant.supervisor.request_normalizer import RequestNormalizer


def test_classification_research():

    normalizer = RequestNormalizer()
    classifier = MissionClassifier()

    context = normalizer.normalize(
        raw_text="investigar historia de roma",
        user_id="test",
        user_role=UserRole.USER,
        session_id="s1",
    )

    classifier.classify(context)

    assert context.classification is not None
    assert context.classification.mission_type.value == "research"
