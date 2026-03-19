from __future__ import annotations

from dataclasses import dataclass, field
from threading import RLock
from time import time
from typing import Any


@dataclass(slots=True)
class FederatedCapabilityRecord:
    candidate_id: str
    version: str
    nodes: list[str]
    state: str
    metadata: dict[str, Any] = field(default_factory=dict)
    updated_at: float = field(default_factory=time)


class FederatedSkillRegistry:
    """
    Network-wide registry of distributed candidate capabilities.
    """

    def __init__(self) -> None:
        self._records: dict[tuple[str, str], FederatedCapabilityRecord] = {}
        self._lock = RLock()

    def upsert(
        self,
        *,
        candidate_id: str,
        version: str,
        nodes: list[str],
        state: str,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        with self._lock:
            self._records[(candidate_id, version)] = FederatedCapabilityRecord(
                candidate_id=candidate_id,
                version=version,
                nodes=sorted(set(nodes)),
                state=state,
                metadata=metadata or {},
            )

    def get(self, candidate_id: str, version: str) -> FederatedCapabilityRecord | None:
        with self._lock:
            return self._records.get((candidate_id, version))

    def all(self) -> list[FederatedCapabilityRecord]:
        with self._lock:
            return list(self._records.values())

    def versions_for_candidate(self, candidate_id: str) -> list[FederatedCapabilityRecord]:
        with self._lock:
            return [
                record
                for (cand_id, _), record in self._records.items()
                if cand_id == candidate_id
            ]
