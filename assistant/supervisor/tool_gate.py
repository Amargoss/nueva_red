from __future__ import annotations

from assistant.orchestration.execution_context import ExecutionContext, ToolExecutionRequest


class ToolGate:
    """
    Decides whether tools may run and prepares tool execution requests.
    """

    def evaluate(self, context: ExecutionContext) -> None:
        if context.policy is None:
            raise RuntimeError("Execution policy must exist before tool gating.")

        auth_allowed = context.authorization_decision.allowed if context.authorization_decision else False
        context.tool_execution_allowed = bool(context.policy.allowed_tools) and auth_allowed
        context.tool_requests = []

        if context.tool_execution_allowed:
            for tool_name in context.policy.allowed_tools:
                context.tool_requests.append(
                    ToolExecutionRequest(
                        request_id=context.request.request_id,
                        tool_name=tool_name,
                        invoked_by="supervisor.tool_gate",
                        input_payload=self._build_payload(context, tool_name),
                        risk_level=context.classification.risk_level if context.classification else 1,
                        authorization_context={
                            "allowed": auth_allowed,
                            "scope": context.policy.authorization_scope,
                        },
                        metadata={"source": context.request.source},
                    )
                )

        context.add_audit(
            "tools.gate_resolved",
            allowed=context.tool_execution_allowed,
            requested_tools=[request.tool_name for request in context.tool_requests],
        )

    def _build_payload(self, context: ExecutionContext, tool_name: str) -> dict:
        entities = context.classification.entities if context.classification else {}
        if tool_name == "linux_system_inspect":
            return {}
        if tool_name in {"filesystem_read", "document_read", "linux_log_read"}:
            return {"path": str(entities["path"]), "max_bytes": int(entities.get("max_bytes", 4096))}
        if tool_name == "process_list":
            return {"limit": int(entities.get("limit", 10))}
        if tool_name == "service_inspect":
            return {"service_name": str(entities["service_name"])}
        if tool_name == "network_host_inspect":
            return {"host": str(entities.get("host", "localhost"))}
        if tool_name == "process_signal":
            return {
                "pid": int(entities["pid"]),
                "signal": int(entities.get("signal", 15)),
                "dry_run": bool(entities.get("dry_run", True)),
            }
        return {"text": context.request.normalized_text}
