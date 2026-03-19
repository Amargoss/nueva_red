from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from assistant.skills.marketplace.candidate_models import SkillCandidate, SkillVersion


@dataclass(slots=True)
class DeploymentGuardDecision:
    allowed: bool
    reason: str
    metadata: dict[str, Any] = field(default_factory=dict)


class DeploymentGuard:
    """
    Final safety gate before deployment.
    """

    def evaluate(
        self,
        *,
        candidate: SkillCandidate,
        version: SkillVersion,
        target_node_count: int,
        fitness_score: float | None,
    ) -> DeploymentGuardDecision:
        if version.state not in {"experimental", "validated", "stable"}:
            return DeploymentGuardDecision(
                allowed=False,
                reason="La versión no está en un estado desplegable.",
                metadata={"state": version.state},
            )

        if target_node_count <= 0:
            return DeploymentGuardDecision(
                allowed=False,
                reason="No hay nodos de destino válidos.",
            )

        if fitness_score is None:
            return DeploymentGuardDecision(
                allowed=False,
                reason="No existe fitness score para esta versión.",
            )

        if target_node_count > 5 and fitness_score < 0.7:
            return DeploymentGuardDecision(
                allowed=False,
                reason="Despliegue amplio bloqueado por fitness insuficiente.",
                metadata={"fitness_score": fitness_score, "target_node_count": target_node_count},
            )

        if "security_sensitive" in candidate.tags:
            return DeploymentGuardDecision(
                allowed=False,
                reason="Deployment guard bloqueó candidate security-sensitive.",
            )

        return DeploymentGuardDecision(
            allowed=True,
            reason="Deployment permitido por el guard.",
            metadata={"fitness_score": fitness_score},
        )
