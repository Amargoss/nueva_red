from __future__ import annotations

from assistant.config.models import ExecutionPlan
from assistant.marketplace.registry import SkillRegistry


class SimulationEnvironment:
    def __init__(self, registry: SkillRegistry | None = None) -> None:
        self.registry = registry

    def evaluate_plan(self, plan: ExecutionPlan) -> dict:
        total_latency = 0.0
        total_cost = 0.0
        success_probs = []

        for step in plan.steps:
            if self.registry and step.skill_name in {d.name for d in self.registry.list_descriptors()}:
                d = self.registry.get_descriptor(step.skill_name)
                m = d.metrics
                total_latency += m.latency_ms
                total_cost += (m.token_cost + m.compute_cost)
                success_probs.append(m.success_rate)
            else:
                total_latency += 700.0
                total_cost += 0.002
                success_probs.append(0.7)

            # query complexity factor
            total_cost += len(str(step.params)) / 20000

        success = 1.0
        for s in success_probs:
            success *= max(0.05, min(0.99, s))

        return {
            "latency_ms": round(total_latency, 2),
            "cost": round(total_cost, 6),
            "success_probability": round(success, 4),
        }
