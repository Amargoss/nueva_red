from __future__ import annotations

from assistant.orchestration.execution_context import ExecutionContext


class ResultAssembler:
    """Builds the canonical supervisor-owned response payload from agent/tool/reflection outputs."""

    def assemble(self, context: ExecutionContext) -> dict[str, object]:
        partial_results = [
            {
                "task_id": result.task_id,
                "agent_id": result.agent_id,
                "role": result.role,
                "success": result.success,
                "content": result.content,
                "structured_result": result.payload.get("structured_result"),
            }
            for result in context.task_results
        ]
        successful_partials = [item for item in partial_results if item["success"]]
        failed_partials = [item for item in partial_results if not item["success"]]
        tool_outputs = {
            result.tool_name: {
                "success": result.success,
                "result": result.result,
                "error": result.error_message,
            }
            for result in context.tool_results
        }
        reflection_notes = [] if context.reflection_result is None else list(context.reflection_result.notes)

        canonical_payload = {
            "request": context.request.normalized_text,
            "mission_type": None if context.classification is None else context.classification.mission_type.value,
            "selected_strategy": context.plan_metadata.get("selected_strategy"),
            "verification": None if context.verification_result is None else {
                "passed": context.verification_result.passed,
                "completeness_score": context.verification_result.completeness_score,
                "missing_requirements": list(context.verification_result.missing_requirements),
            },
            "summary": {
                "successful_agents": [item["agent_id"] for item in successful_partials],
                "failed_agents": [item["agent_id"] for item in failed_partials],
                "tool_names": list(tool_outputs.keys()),
                "reflection_notes": reflection_notes,
            },
            "partials": partial_results,
            "tool_outputs": tool_outputs,
            "continuity": {
                "profile_preferences": dict(context.profile_preferences),
                "strategic_hint": context.strategic_hint,
            },
        }
        context.assembled_result = canonical_payload
        context.add_audit(
            "results.assembled",
            partial_result_count=len(partial_results),
            successful_agent_count=len(successful_partials),
            failed_agent_count=len(failed_partials),
            tool_output_count=len(tool_outputs),
        )
        return canonical_payload
