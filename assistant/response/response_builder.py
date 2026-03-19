from __future__ import annotations

from assistant.orchestration.execution_context import ExecutionContext


class ResponseBuilder:
    """
    Builds the final assistant response.
    """

    def build(self, context: ExecutionContext) -> None:

        if context.reflection_result is None:
            raise RuntimeError("Reflection result missing")

        context.final_response = context.reflection_result.reviewed_text

        context.add_audit("response.built")
