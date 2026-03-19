from __future__ import annotations

from threading import RLock
from typing import Any

from assistant.learning.hypothesis_models import Hypothesis


class HypothesisMemory:
    """
    Persistent store for generated and evaluated hypotheses.
    """

    def __init__(self) -> None:
        self._items: list[Hypothesis] = []
        self._lock = RLock()

    def add(self, hypothesis: Hypothesis) -> None:
        with self._lock:
            self._items.append(hypothesis)

    def all(self) -> list[Hypothesis]:
        with self._lock:
            return list(self._items)

    def latest(self) -> Hypothesis | None:
        with self._lock:
            if not self._items:
                return None
            return self._items[-1]

    def by_status(self, status: str) -> list[Hypothesis]:
        with self._lock:
            return [item for item in self._items if item.status == status]

    def summary(self) -> dict[str, Any]:
        with self._lock:
            total = len(self._items)
            by_status: dict[str, int] = {}
            for item in self._items:
                by_status[item.status] = by_status.get(item.status, 0) + 1

            return {
                "total_hypotheses": total,
                "status_distribution": by_status,
            }
