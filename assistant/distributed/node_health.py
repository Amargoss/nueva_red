from __future__ import annotations

from dataclasses import dataclass, field
from time import time
from typing import Any


@dataclass(slots=True)
class NodeHealth:
    node_id: str
    heartbeat_age_seconds: float
    cpu_load: float
    memory_pressure: float
    online: bool
    metadata: dict[str, Any] = field(default_factory=dict)
    checked_at: float = field(default_factory=time)


class NodeHealthChecker:
    """
    Evaluates whether a node is safe for rollout and runtime participation.
    """

    def evaluate(self, health: NodeHealth) -> tuple[bool, str]:
        if not health.online:
            return False, "Nodo offline."
        if health.heartbeat_age_seconds > 30:
            return False, "Heartbeat demasiado antiguo."
        if health.cpu_load > 0.9:
            return False, "CPU demasiado alta."
        if health.memory_pressure > 0.9:
            return False, "Presión de memoria demasiado alta."
        return True, "Nodo saludable."
