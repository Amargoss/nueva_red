from __future__ import annotations

from assistant.orchestration.execution_context import (
    ExecutionContext,
    MemoryUpdateDecision,
    MemoryScope,
)


class MemoryWriter:
    """
    Decides and performs memory persistence.
    """

    def write(self, context: ExecutionContext) -> None:

        # If there is no response there is nothing to store
        if not context.final_response:
            return

        # Determine memory scope
        scope = MemoryScope.CONVERSATION

        if context.policy is not None:
            scope = context.policy.memory_scope

        if scope == MemoryScope.NONE:
            return

        records = [
            {
                "user": context.request.normalized_text,
                "assistant": context.final_response,
            }
        ]

        decision = MemoryUpdateDecision(
            scope=scope,
            should_persist=True,
            records=records,
        )

        context.memory_update = decision

        context.add_audit("memory.updated")
