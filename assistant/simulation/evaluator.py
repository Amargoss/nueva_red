from __future__ import annotations


class PlanEvaluator:
    def score(self, simulation: dict) -> float:
        return (simulation["success_probability"] * 100) - simulation["latency_ms"] / 1000 - simulation["cost"] * 100
