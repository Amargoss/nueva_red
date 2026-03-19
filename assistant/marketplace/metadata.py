from __future__ import annotations

from dataclasses import asdict

from assistant.config.models import SkillDescriptor


class MetadataStore:
    def __init__(self) -> None:
        self._store: dict[str, dict] = {}

    def upsert(self, descriptor: SkillDescriptor) -> None:
        self._store[descriptor.name] = asdict(descriptor)

    def get(self, skill_name: str) -> dict | None:
        return self._store.get(skill_name)

    def all(self) -> list[dict]:
        return list(self._store.values())
