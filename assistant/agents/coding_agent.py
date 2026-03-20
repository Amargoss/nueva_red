from __future__ import annotations

from assistant.agents.contracts import AgentCapability, AgentExecutionInput
from assistant.agents.result_models import AgentStructuredResult


class CodingAgent:
    agent_id = "coding_agent"
    capabilities = (
        AgentCapability(
            role="implementer",
            mission_types=("coding", "system_modification"),
            task_keywords=("code", "implement", "fix", "test", "refactor"),
            expected_outputs=("verified_completion", "recovered_completion", "agent_result"),
            handoff_targets=("conversation_agent",),
        ),
    )

    def suggest(self, task: str) -> str:
        return f"Coding agent suggests modular implementation for: {task}"

    def run(self, execution_input: AgentExecutionInput) -> dict[str, object]:
        suggestion = self.suggest(execution_input.objective)
        implementation_plan = [
            f"analyze_request:{execution_input.normalized_request}",
            f"implement_step:{execution_input.objective}",
            "add_or_update_tests",
            "prepare_supervisor_handoff",
        ]
        result = AgentStructuredResult(
            summary=f"{suggestion}; implementation_plan={implementation_plan}",
            output_type=execution_input.expected_output,
            evidence=[execution_input.objective, execution_input.normalized_request],
            artifacts=["implementation_plan", f"steps:{implementation_plan}"],
            handoff="conversation_agent",
            metadata={"role": "implementer", "implementation_plan": implementation_plan},
        )
        return {
            "summary": result.summary,
            "output_type": result.output_type,
            "evidence": result.evidence,
            "artifacts": result.artifacts,
            "handoff": result.handoff,
            "metadata": result.metadata,
        }
