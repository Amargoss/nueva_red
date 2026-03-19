from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class BackpressureDecision:
    allowed: bool
    max_new_jobs: int
    reason: str


class EvolutionBackpressure:
    """
    Limits new evolutionary work under queue or load pressure.
    """

    def decide(self, *, queue_depth: int, cpu_load: float, memory_pressure: float) -> BackpressureDecision:
        if queue_depth > 50 or cpu_load > 0.9 or memory_pressure > 0.9:
            return BackpressureDecision(
                allowed=False,
                max_new_jobs=0,
                reason="Presión crítica: se bloquean nuevos trabajos evolutivos.",
            )

        if queue_depth > 20 or cpu_load > 0.75 or memory_pressure > 0.75:
            return BackpressureDecision(
                allowed=True,
                max_new_jobs=1,
                reason="Presión moderada: solo un trabajo nuevo permitido.",
            )

        return BackpressureDecision(
            allowed=True,
            max_new_jobs=5,
            reason="Sistema estable: se permiten trabajos normales.",
        )
