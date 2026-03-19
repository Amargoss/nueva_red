from __future__ import annotations

from typing import Any

from assistant.telemetry.evolution_log import EvolutionLog


class ObservationLogger:
    """
    Specialized logger for shadow observations.
    """

    def __init__(self, evolution_log: EvolutionLog | None = None) -> None:
        self.evolution_log = evolution_log or EvolutionLog()

    def log(self, observation: dict[str, Any]) -> None:
        event = {
            "event_type": "shadow_observation",
            "payload": observation,
        }
        self.evolution_log.append(event)

    def all(self) -> list[dict[str, Any]]:
        return self.evolution_log.all()
