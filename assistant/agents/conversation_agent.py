from __future__ import annotations

from collections import Counter
import re

from assistant.agents.contracts import AgentCapability, AgentExecutionInput
from assistant.agents.result_models import AgentStructuredResult


class ConversationAgent:
    agent_id = "conversation_agent"
    capabilities = (
        AgentCapability(
            role="synthesizer",
            mission_types=("chat", "research", "analysis", "coding", "memory_query"),
            task_keywords=("summarize", "respond", "explain", "compare", "final"),
            expected_outputs=("verified_completion", "baseline_completion", "fallback_completion", "agent_result"),
        ),
    )
    INTENT_KEYWORDS = {
        "email": {"email", "mail", "send", "inbox", "message"},
        "document": {"pdf", "document", "file", "extract", "read"},
        "research": {"search", "research", "find", "lookup", "web", "investigate"},
    }

    def _tokens(self, text: str) -> set[str]:
        return set(re.findall(r"[a-zA-Z0-9_]+", text.lower()))

    def interpret(self, message: str) -> dict:
        tokens = self._tokens(message)
        scores = Counter()
        for intent, kws in self.INTENT_KEYWORDS.items():
            overlap = len(tokens & kws)
            if overlap:
                scores[intent] += overlap
        intent = scores.most_common(1)[0][0] if scores else "research"
        confidence = float(scores[intent] / max(len(tokens), 1)) if scores else 0.25
        return {"intent": intent, "confidence": round(confidence, 3), "entities": {"raw": message, "tokens": list(tokens)}}

    def run(self, execution_input: AgentExecutionInput) -> dict[str, object]:
        prior_results = list(execution_input.context_hints.get("prior_results", []))
        prior_summaries = [str(item.get("summary", "")) for item in prior_results if item.get("summary")]
        summary = (
            f"Synthesized supervisor-ready response for '{execution_input.objective}' "
            f"from request '{execution_input.normalized_request}'."
        )
        if prior_summaries:
            summary = f"{summary} Prior worker outputs: {' | '.join(prior_summaries[:3])}."
        result = AgentStructuredResult(
            summary=summary,
            output_type=execution_input.expected_output,
            evidence=[execution_input.objective, *prior_summaries[:2]],
            artifacts=["supervisor_response_draft"],
            handoff="supervisor_finalize",
            metadata={
                "role": "synthesizer",
                "used_prior_results": bool(prior_summaries),
                "source_count": len(prior_summaries),
            },
        )
        return {
            "summary": result.summary,
            "output_type": result.output_type,
            "evidence": result.evidence,
            "artifacts": result.artifacts,
            "handoff": result.handoff,
            "metadata": result.metadata,
        }
