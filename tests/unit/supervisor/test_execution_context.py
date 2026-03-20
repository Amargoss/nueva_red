from assistant.authorization.role_models import UserRole
from assistant.orchestration.execution_context import (
    AgentTaskResult,
    ExecutionContext,
    NormalizedRequest,
)


def build_request() -> NormalizedRequest:
    return NormalizedRequest(
        request_id="req-1",
        session_id="session-1",
        user_id="christian",
        user_role=UserRole.ADMIN_OWNER,
        source="text",
        raw_text="Hola AVI",
        normalized_text="Hola AVI",
        metadata={"origin": "unit-test"},
        approval_granted=False,
    )


def test_execution_context_adds_audit_entries() -> None:
    context = ExecutionContext(request=build_request())

    context.add_audit("request.normalized")
    context.add_audit("mission.classified", mission_type="chat")

    assert context.audit_log == ["request.normalized", "mission.classified"]
    assert context.audit_entries[1].details["mission_type"] == "chat"


def test_execution_context_rejects_empty_audit_entries() -> None:
    context = ExecutionContext(request=build_request())

    try:
        context.add_audit("   ")
        assert False
    except ValueError as exc:
        assert "cannot be empty" in str(exc).lower()


def test_execution_context_returns_latest_result_for_agent() -> None:
    context = ExecutionContext(request=build_request())

    context.task_results.append(
        AgentTaskResult(
            task_id="t1",
            agent_id="writer_agent",
            role="writer",
            success=True,
            content="primer borrador",
            payload={},
        )
    )

    context.task_results.append(
        AgentTaskResult(
            task_id="t2",
            agent_id="writer_agent",
            role="writer",
            success=True,
            content="respuesta final",
            payload={},
        )
    )

    result = context.latest_result_for_agent("writer_agent")

    assert result is not None
    assert result.task_id == "t2"
