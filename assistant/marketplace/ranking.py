from __future__ import annotations

from assistant.config.models import SkillDescriptor


class SkillRanker:
    def score(self, descriptor: SkillDescriptor) -> float:
        m = descriptor.metrics
        return (m.success_rate * 100) - (m.latency_ms / 1000) - (m.token_cost * 100) - (m.compute_cost * 100)
