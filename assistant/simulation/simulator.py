from __future__ import annotations

from assistant.config.models import ExecutionPlan
from assistant.simulation.environment import SimulationEnvironment
from assistant.simulation.evaluator import PlanEvaluator


class SimulationEngine:
    def __init__(self, environment: SimulationEnvironment | None = None, evaluator: PlanEvaluator | None = None) -> None:
        self.environment = environment or SimulationEnvironment()
        self.evaluator = evaluator or PlanEvaluator()

    def choose_best_plan(self, alternatives: list[ExecutionPlan]) -> ExecutionPlan:
        best = alternatives[0]
        best_score = float("-inf")
        for plan in alternatives:
            metrics = self.environment.evaluate_plan(plan)
            plan.estimated_latency_ms = metrics["latency_ms"]
            plan.estimated_cost = metrics["cost"]
            plan.success_probability = metrics["success_probability"]
            score = self.evaluator.score(metrics)
            if score > best_score:
                best_score = score
                best = plan
        return best
