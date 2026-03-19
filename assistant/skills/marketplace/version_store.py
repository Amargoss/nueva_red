from __future__ import annotations

from threading import RLock

from assistant.skills.marketplace.candidate_models import SkillVersion


class VersionStore:
    """
    Stores version history for candidate capabilities.
    """

    def __init__(self) -> None:
        self._items: list[SkillVersion] = []
        self._lock = RLock()

    def add(self, version: SkillVersion) -> None:
        with self._lock:
            self._items.append(version)

    def all(self) -> list[SkillVersion]:
        with self._lock:
            return list(self._items)

    def latest_for_candidate(self, candidate_id: str) -> SkillVersion | None:
        with self._lock:
            versions = [item for item in self._items if item.candidate_id == candidate_id]
            if not versions:
                return None
            return sorted(versions, key=lambda item: item.version_number)[-1]

    def next_version_number(self, candidate_id: str) -> int:
        latest = self.latest_for_candidate(candidate_id)
        if latest is None:
            return 1
        return latest.version_number + 1
