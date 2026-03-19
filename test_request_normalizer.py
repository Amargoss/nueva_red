from assistant.authorization.role_models import UserRole
from assistant.supervisor.request_normalizer import RequestNormalizer


def test_request_normalization():

    normalizer = RequestNormalizer()

    context = normalizer.normalize(
        raw_text=" Hola AVI ",
        user_id="christian",
        user_role=UserRole.ADMIN_OWNER,
        session_id="session1",
    )

    assert context.request.normalized_text == "Hola AVI"
    assert context.audit_log == ["request.normalized"]
