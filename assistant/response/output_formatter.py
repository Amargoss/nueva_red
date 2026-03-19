from __future__ import annotations

from assistant.orchestration.execution_context import ExecutionContext


class OutputFormatter:
    """
    Creates the final output envelope returned by the system.
    """

    def format(self, context: ExecutionContext) -> None:

        context.output_envelope = {
            "response": context.final_response,
            "audit": context.audit_log,
            "memory_update": context.memory_update.records
            if context.memory_update
            else [],
        }

        context.add_audit("output.formatted")
