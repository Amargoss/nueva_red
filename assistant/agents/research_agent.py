from __future__ import annotations

from assistant.agents.contracts import AgentCapability, AgentExecutionInput
from assistant.agents.result_models import AgentStructuredResult


class ResearchAgent:
    agent_id = "research_agent"
    capabilities = (
        AgentCapability(
            role="researcher",
            mission_types=("research", "analysis"),
            task_keywords=("search", "research", "investigate", "compare", "decompose"),
            expected_outputs=("verified_completion", "baseline_completion"),
            handoff_targets=("conversation_agent",),
        ),
    )

    def enrich(self, query: str) -> dict:
        return {"research_goal": query, "keywords": query.split()[:5]}

    def run(self, execution_input: AgentExecutionInput) -> dict[str, object]:
        enriched = self.enrich(execution_input.normalized_request)
        objective_tokens = execution_input.objective.lower().split()
        research_brief = {
            "goal": execution_input.normalized_request,
            "focus_terms": enriched["keywords"],
            "analysis_mode": "comparative" if "compare" in objective_tokens else "direct",
            "proposed_queries": [
                f"{execution_input.normalized_request} overview",
                f"{execution_input.normalized_request} latest context",
            ],
        }
        result = AgentStructuredResult(
            summary=(
                f"Research findings collected for '{execution_input.objective}' "
                f"with focus_terms={research_brief['focus_terms']} and mode={research_brief['analysis_mode']}."
            ),
            output_type=execution_input.expected_output,
            evidence=[
                f"keyword:{keyword}"
                for keyword in enriched["keywords"]
            ] + [f"query:{query}" for query in research_brief["proposed_queries"]],
            artifacts=[
                f"research_goal:{enriched['research_goal']}",
                f"research_brief:{research_brief}",
            ],
            handoff="conversation_agent",
            metadata={"role": "researcher", "research_brief": research_brief},
        )
        return {
            "summary": result.summary,
            "output_type": result.output_type,
            "evidence": result.evidence,
            "artifacts": result.artifacts,
            "handoff": result.handoff,
            "metadata": result.metadata,
        }
