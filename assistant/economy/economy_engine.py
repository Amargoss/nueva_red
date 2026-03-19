from __future__ import annotations

from assistant.config.models import SkillDescriptor
from assistant.economy.optimizer import SkillOptimizer


class EconomyEngine:
    def __init__(self, optimizer: SkillOptimizer | None = None) -> None:
        self.optimizer = optimizer or SkillOptimizer()

    def choose_best(self, candidates: list[SkillDescriptor]) -> SkillDescriptor | None:
        if not candidates:
            return None
        return max(candidates, key=self.optimizer.value_score)
