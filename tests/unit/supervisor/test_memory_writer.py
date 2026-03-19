from assistant.memory.memory_writer import MemoryWriter
from assistant.authorization.role_models import UserRole
from assistant.supervisor.request_normalizer import RequestNormalizer


def test_memory_writer():

    writer = MemoryWriter()

    normalizer = RequestNormalizer()

    context = normalizer.normalize(
        raw_text="hola",
        user_id="test",
        user_role=UserRole.USER,
        session_id="s1",
    )

    context.final_response = "respuesta"

    writer.write(context)

    assert context.memory_update is not None
