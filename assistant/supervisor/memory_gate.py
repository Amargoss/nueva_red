from __future__ import annotations

from assistant.orchestration.execution_context import ExecutionContext, MemoryScope


class MemoryGate:
    """
    Decides whether the current execution may write memory.
    """

    def evaluate(self, context: ExecutionContext) -> None:
        if context.policy is None:
            raise RuntimeError("Execution policy must exist before memory gating.")

        context.memory_write_allowed = context.policy.memory_scope != MemoryScope.NONE
        context.add_audit(
            "memory.gate_resolved",
            allowed=context.memory_write_allowed,
            scope=context.policy.memory_scope.value,
        )
