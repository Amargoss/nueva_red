from __future__ import annotations

from assistant.config.models import SkillDescriptor
from assistant.economy.cost_model import CostModel


class SkillOptimizer:
    def __init__(self, cost_model: CostModel | None = None) -> None:
        self.cost_model = cost_model or CostModel()

    def value_score(self, descriptor: SkillDescriptor) -> float:
        benefit = descriptor.metrics.success_rate
        cost = self.cost_model.total_cost(descriptor)
        return benefit / max(cost, 1e-6)
