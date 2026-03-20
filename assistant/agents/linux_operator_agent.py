from __future__ import annotations

from assistant.agents.contracts import AgentCapability, AgentExecutionInput
from assistant.agents.result_models import AgentStructuredResult


class LinuxOperatorAgent:
    agent_id = "linux_operator_agent"
    capabilities = (
        AgentCapability(
            role="operator",
            mission_types=("tool_use", "system_modification"),
            task_keywords=("inspect", "log", "service", "process", "filesystem", "linux"),
            expected_outputs=("agent_result", "baseline_completion"),
            handoff_targets=("tool_gate", "conversation_agent"),
        ),
    )

    def run(self, execution_input: AgentExecutionInput) -> dict[str, object]:
        operation_plan = {
            "requested_tools": list(execution_input.requested_tools),
            "objective": execution_input.objective,
            "request": execution_input.normalized_request,
            "mode": "inspection" if "inspect" in execution_input.objective.lower() or "read" in execution_input.objective.lower() else "operation",
        }
        result = AgentStructuredResult(
            summary=f"Prepared Linux operator action for '{execution_input.objective}' with plan={operation_plan}.",
            output_type=execution_input.expected_output,
            evidence=[f"requested_tools:{','.join(execution_input.requested_tools)}"],
            artifacts=["linux_operation_ready", f"operation_plan:{operation_plan}"],
            handoff="tool_gate",
            metadata={"role": "operator", "operation_plan": operation_plan},
        )
        return {
            "summary": result.summary,
            "output_type": result.output_type,
            "evidence": result.evidence,
            "artifacts": result.artifacts,
            "handoff": result.handoff,
            "metadata": result.metadata,
        }
