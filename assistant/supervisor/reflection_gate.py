from __future__ import annotations

from assistant.orchestration.execution_context import (
    ExecutionContext,
    ReflectionResult,
)


class ReflectionGate:
    """
    Performs basic reflection over agent outputs.
    """

    def review(self, context: ExecutionContext) -> None:

        if not context.task_results:
            raise RuntimeError("No results to review.")

        combined_text = "\n".join(result.content for result in context.task_results)

        reflection = ReflectionResult(
            passed=True,
            reviewed_text=combined_text,
            notes=["Basic reflection completed"],
        )

        context.reflection_result = reflection
        context.add_audit("reflection.completed")
