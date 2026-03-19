from __future__ import annotations

from threading import RLock

from assistant.config.models import Experience
from assistant.learning.experience_models import ExperienceRecord


class ExperienceStore:
    """
    Backward compatible experience store.

    Keeps legacy Experience objects and new structured ExperienceRecord items.
    """

    def __init__(self) -> None:
        self._legacy_items: list[Experience] = []
        self._records: list[ExperienceRecord] = []
        self._lock = RLock()

    # Legacy API
    def add(self, exp: Experience) -> None:
        with self._lock:
            self._legacy_items.append(exp)

    def all(self) -> list[Experience]:
        with self._lock:
            return list(self._legacy_items)

    # New API
    def add_record(self, record: ExperienceRecord) -> None:
        with self._lock:
            self._records.append(record)

    def list_records(self) -> list[ExperienceRecord]:
        with self._lock:
            return list(self._records)

    def latest_record(self) -> ExperienceRecord | None:
        with self._lock:
            if not self._records:
                return None
            return self._records[-1]

    def clear_records(self) -> None:
        with self._lock:
            self._records.clear()
