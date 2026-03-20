from assistant.authorization.role_models import UserRole
from assistant.orchestration.execution_context import (
    AgentTaskResult,
    ExecutionContext,
    ReflectionResult,
    NormalizedRequest,
    ToolExecutionResult,
)
from assistant.response.response_builder import ResponseBuilder
from assistant.supervisor.result_assembler import ResultAssembler


def test_response_builder() -> None:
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
    context.task_results.append(
        AgentTaskResult(
            task_id="task-1",
            agent_id="research_agent",
            role="researcher",
            success=True,
            content="research_agent completed task",
            payload={
                "structured_result": {
                    "summary": "hallazgo parcial",
                    "evidence": ["fuente:a", "fuente:b"],
                    "handoff": "conversation_agent",
                }
            },
        )
    )
    context.tool_results.append(
        ToolExecutionResult(
            success=True,
            tool_name="web_search",
            result="resultado tool",
            error_code=None,
            error_message=None,
            metadata={},
        )
    )

    assembler = ResultAssembler()
    assembler.assemble(context)
    builder = ResponseBuilder()
    builder.build(context)

    assert context.final_response is not None
    assert "Supervisor summary" in context.final_response
    assert "resultado tool" in context.final_response
    assert "hallazgo parcial" in context.final_response
