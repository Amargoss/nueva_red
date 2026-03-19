from __future__ import annotations

from assistant.config.models import SkillDescriptor
from assistant.marketplace.metadata import MetadataStore


class SkillRegistry:
    def __init__(self) -> None:
        self._descriptors: dict[str, SkillDescriptor] = {}
        self._instances: dict[str, object] = {}
        self.metadata = MetadataStore()

    def register(self, descriptor: SkillDescriptor, instance: object) -> None:
        self._descriptors[descriptor.name] = descriptor
        self._instances[descriptor.name] = instance
        self.metadata.upsert(descriptor)

    def list_descriptors(self) -> list[SkillDescriptor]:
        return list(self._descriptors.values())

    def get_descriptor(self, name: str) -> SkillDescriptor:
        return self._descriptors[name]

    def get_instance(self, name: str):
        return self._instances[name]

    def track_usage(self, name: str, success: bool, latency_ms: float | None = None) -> None:
        d = self._descriptors[name]
        m = d.metrics
        prev_count = m.usage_count
        m.usage_count += 1

        if latency_ms is not None:
            # Running average latency
            m.latency_ms = ((m.latency_ms * prev_count) + latency_ms) / max(m.usage_count, 1)

        if success:
            m.success_rate = min(0.995, m.success_rate + 0.001)
        else:
            m.success_rate = max(0.0, m.success_rate - 0.02)
