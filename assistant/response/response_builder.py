from __future__ import annotations

from assistant.orchestration.execution_context import ExecutionContext


class ResponseBuilder:
    """Renders the final human-readable response from the canonical assembled supervisor payload."""

    def build(self, context: ExecutionContext) -> None:
        if context.assembled_result is None:
            raise RuntimeError("Assembled result must exist before building the final response.")

        assembled = context.assembled_result
        verification = assembled.get("verification") or {}
        summary = assembled.get("summary") or {}
        partials = assembled.get("partials") or []
        tool_outputs = assembled.get("tool_outputs") or {}
        continuity = assembled.get("continuity") or {}

        headline = (
            f"Supervisor summary for '{assembled.get('request', context.request.normalized_text)}' "
            f"(strategy={assembled.get('selected_strategy')}, mission={assembled.get('mission_type')})."
        )
        verification_line = (
            f"Verification: passed={verification.get('passed')} "
            f"completeness={verification.get('completeness_score')} "
            f"missing={verification.get('missing_requirements', [])}"
        )

        agent_lines = [
            self._render_agent_partial(partial)
            for partial in partials
        ]
        tool_lines = [
            self._render_tool_result(tool_name, tool_payload)
            for tool_name, tool_payload in tool_outputs.items()
        ]

        continuity_lines: list[str] = []
        profile_preferences = continuity.get("profile_preferences") or {}
        if profile_preferences:
            rendered = ", ".join(f"{key}={value}" for key, value in sorted(profile_preferences.items()))
            continuity_lines.append(f"Preferencias recordadas: {rendered}")
        strategic_hint = continuity.get("strategic_hint") or {}
        strategic_query = strategic_hint.get("content", {}).get("query") if isinstance(strategic_hint, dict) else None
        if strategic_query:
            continuity_lines.append(f"Memoria estratégica relevante: {strategic_query}")

        summary_lines = [
            f"Successful agents: {summary.get('successful_agents', [])}",
            f"Failed agents: {summary.get('failed_agents', [])}",
            f"Tools used: {summary.get('tool_names', [])}",
        ]
        if summary.get("reflection_notes"):
            summary_lines.append(f"Reflection notes: {summary['reflection_notes']}")

        sections = [headline, verification_line, *summary_lines]
        if agent_lines:
            sections.append("Agent outputs:\n" + "\n".join(agent_lines))
        if tool_lines:
            sections.append("Tools:\n" + "\n".join(tool_lines))
        if continuity_lines:
            sections.append("\n".join(continuity_lines))

        context.final_response = "\n\n".join(section for section in sections if section).strip()
        context.add_audit(
            "response.built",
            has_agents=bool(agent_lines),
            has_tools=bool(tool_lines),
            partial_output_count=len(agent_lines),
            retrieved_memory_count=len(context.retrieved_memories),
        )

    def _render_agent_partial(self, partial: dict[str, object]) -> str:
        structured_result = partial.get("structured_result") or {}
        summary = structured_result.get("summary", partial.get("content", ""))
        evidence = structured_result.get("evidence", [])
        handoff = structured_result.get("handoff")
        return (
            f"{partial.get('agent_id')}[{partial.get('role')}] success={partial.get('success')} "
            f"summary={summary} evidence={evidence} handoff={handoff}"
        )

    def _render_tool_result(self, tool_name: str, payload: dict[str, object]) -> str:
        result = payload.get("result")
        if not isinstance(result, dict):
            return f"{tool_name}: {result}"
        if tool_name == "linux_system_inspect":
            return (
                "linux_system_inspect: "
                f"hostname={result.get('hostname')} kernel={result.get('kernel')} "
                f"user={result.get('user')} cwd={result.get('cwd')}"
            )
        if tool_name in {"document_read", "linux_log_read", "filesystem_read"}:
            preview = str(result.get("content", "")).splitlines()[:3]
            rendered_preview = " | ".join(preview)
            return f"{tool_name}: path={result.get('path')} preview={rendered_preview}"
        if tool_name == "network_host_inspect":
            return f"network_host_inspect: host={result.get('host')} addresses={result.get('addresses')}"
        if tool_name == "process_list":
            return f"process_list: {len(result.get('processes', []))} processes inspected"
        if tool_name == "service_inspect":
            details = result.get("details", {})
            return f"service_inspect: service={result.get('service_name')} active={details.get('activestate')} sub={details.get('substate')}"
        if payload.get("success"):
            return f"{tool_name}: {result}"
        return f"{tool_name} error: {payload.get('error')}"
