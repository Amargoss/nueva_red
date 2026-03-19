from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from assistant.skills.marketplace.candidate_models import SkillCandidate


@dataclass(slots=True)
class EvolutionPolicyDecision:
    allowed: bool
    requires_approval: bool
    blocked: bool
    reason: str
    metadata: dict[str, Any] = field(default_factory=dict)


class EvolutionPolicy:
    """
    Central policy for deciding whether an evolutionary change is:
    - allowed automatically
    - requires approval
    - blocked
    """

    def evaluate_candidate(
        self,
        *,
        candidate: SkillCandidate,
        fitness_score: float,
        target_scope: str,
    ) -> EvolutionPolicyDecision:
        high_risk_tags = {"system_modification", "security_sensitive", "distributed_global"}
        candidate_tags = set(candidate.tags)

        if high_risk_tags & candidate_tags:
            return EvolutionPolicyDecision(
                allowed=False,
                requires_approval=False,
                blocked=True,
                reason="La capability toca un ámbito de alto riesgo explícitamente bloqueado.",
                metadata={"matched_tags": sorted(high_risk_tags & candidate_tags)},
            )

        if target_scope == "global" and fitness_score < 0.75:
            return EvolutionPolicyDecision(
                allowed=False,
                requires_approval=True,
                blocked=False,
                reason="El despliegue global requiere mayor fitness o aprobación humana.",
                metadata={"fitness_score": fitness_score},
            )

        if target_scope == "distributed" and fitness_score < 0.6:
            return EvolutionPolicyDecision(
                allowed=False,
                requires_approval=True,
                blocked=False,
                reason="El rollout distribuido requiere aprobación por fitness insuficiente.",
                metadata={"fitness_score": fitness_score},
            )

        if candidate.implementation_kind == "workflow_skill" and fitness_score >= 0.55:
            return EvolutionPolicyDecision(
                allowed=True,
                requires_approval=False,
                blocked=False,
                reason="Capability permitida automáticamente bajo política evolutiva.",
                metadata={"fitness_score": fitness_score},
            )

        return EvolutionPolicyDecision(
            allowed=False,
            requires_approval=True,
            blocked=False,
            reason="La capability requiere revisión manual por no cumplir regla de aprobación automática.",
            metadata={"fitness_score": fitness_score},
        )
