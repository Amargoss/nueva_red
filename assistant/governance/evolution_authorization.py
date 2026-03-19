from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


AuthorizationLevel = Literal[
    "observe",
    "experiment",
    "candidate",
    "local_deploy",
    "distributed_deploy",
    "global_deploy",
    "system_modify",
]


@dataclass(slots=True)
class EvolutionAuthorizationDecision:
    allowed: bool
    required_role: str
    reason: str


class EvolutionAuthorization:
    """
    Role-based authorization for evolutionary actions.
    """

    ROLE_MATRIX = {
        "viewer": {"observe"},
        "operator": {"observe", "experiment", "candidate"},
        "maintainer": {"observe", "experiment", "candidate", "local_deploy"},
        "admin": {
            "observe",
            "experiment",
            "candidate",
            "local_deploy",
            "distributed_deploy",
            "global_deploy",
            "system_modify",
        },
    }

    def authorize(self, *, actor_role: str, level: AuthorizationLevel) -> EvolutionAuthorizationDecision:
        allowed_levels = self.ROLE_MATRIX.get(actor_role, set())

        if level in allowed_levels:
            return EvolutionAuthorizationDecision(
                allowed=True,
                required_role=actor_role,
                reason=f"Rol '{actor_role}' autorizado para '{level}'.",
            )

        required_role = self._required_role_for(level)
        return EvolutionAuthorizationDecision(
            allowed=False,
            required_role=required_role,
            reason=f"Rol '{actor_role}' insuficiente para '{level}'.",
        )

    def _required_role_for(self, level: AuthorizationLevel) -> str:
        for role, levels in self.ROLE_MATRIX.items():
            if level in levels:
                return role
        return "admin"
