from __future__ import annotations

from assistant.config.models import SkillDescriptor


class CostModel:
    def total_cost(self, descriptor: SkillDescriptor) -> float:
        m = descriptor.metrics
        usage_penalty = 0.000001 * m.usage_count
        reliability_penalty = (1 - m.success_rate) * 0.01
        return m.token_cost + m.compute_cost + (m.latency_ms / 1_000_000) + usage_penalty + reliability_penalty
