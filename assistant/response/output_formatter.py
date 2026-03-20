from __future__ import annotations

from assistant.orchestration.execution_context import ExecutionContext


class OutputFormatter:
    """
    Creates the final output envelope returned by the system.
    """

    def format(self, context: ExecutionContext) -> None:
        context.add_audit("output.formatted", output_mode=None if context.policy is None else context.policy.output_mode)
        context.output_envelope = {
            "response": context.final_response,
            "audit": context.audit_log,
            "audit_entries": [
                {"event": entry.event, "details": entry.details}
                for entry in context.audit_entries
            ],
            "agent_results": [
                {
                    "task_id": result.task_id,
                    "agent_id": result.agent_id,
                    "role": result.role,
                    "success": result.success,
                    "content": result.content,
                    "payload": result.payload,
                }
                for result in context.task_results
            ],
            "assembled_result": context.assembled_result,
            "memory_update": context.memory_update.records if context.memory_update else [],
            "retrieved_memories": context.retrieved_memories,
            "profile_preferences": context.profile_preferences,
            "tool_results": [
                {
                    "tool_name": result.tool_name,
                    "success": result.success,
                    "result": result.result,
                    "error_code": result.error_code,
                    "error_message": result.error_message,
                    "metadata": result.metadata,
                }
                for result in context.tool_results
            ],
            "requires_confirmation": context.requires_confirmation,
            "requires_approval": context.requires_approval,
            "verification": None if context.verification_result is None else {
                "passed": context.verification_result.passed,
                "completeness_score": context.verification_result.completeness_score,
                "missing_requirements": list(context.verification_result.missing_requirements),
                "rationale": context.verification_result.rationale,
            },
        }
