from assistant.response.response_builder import ResponseBuilder
from assistant.orchestration.execution_context import (
    ExecutionContext,
    ReflectionResult,
    NormalizedRequest,
)
from assistant.authorization.role_models import UserRole


def test_response_builder():

    request = NormalizedRequest(
        request_id="1",
        session_id="1",
        user_id="test",
        user_role=UserRole.USER,
        source="text",
        raw_text="hola",
        normalized_text="hola",
        metadata={},
        approval_granted=False,
    )

    context = ExecutionContext(request=request)

    context.reflection_result = ReflectionResult(
        passed=True,
        reviewed_text="respuesta final",
        notes=[],
    )

    builder = ResponseBuilder()

    builder.build(context)

    assert context.final_response == "respuesta final"
