from __future__ import annotations

from dataclasses import asdict

from assistant.distributed.federated_skill_registry import FederatedCapabilityRecord
from assistant.persistence.sqlite_store import SQLiteStore


class PersistentFederatedSkillRegistry:
    """
    SQLite-backed federated capability registry.
    """

    def __init__(self, sqlite_store: SQLiteStore) -> None:
        self.store = sqlite_store

    def _key(self, candidate_id: str, version: str) -> str:
        return f"{candidate_id}::{version}"

    def upsert(
        self,
        *,
        candidate_id: str,
        version: str,
        nodes: list[str],
        state: str,
        metadata: dict | None = None,
    ) -> None:
        record = FederatedCapabilityRecord(
            candidate_id=candidate_id,
            version=version,
            nodes=sorted(set(nodes)),
            state=state,
            metadata=metadata or {},
        )
        self.store.upsert(self._key(candidate_id, version), asdict(record))

    def get(self, candidate_id: str, version: str) -> FederatedCapabilityRecord | None:
        payload = self.store.get(self._key(candidate_id, version))
        if payload is None:
            return None
        return FederatedCapabilityRecord(**payload)

    def all(self) -> list[FederatedCapabilityRecord]:
        return [FederatedCapabilityRecord(**item) for item in self.store.all()]
