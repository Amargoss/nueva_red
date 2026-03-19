from __future__ import annotations

from threading import RLock
from typing import Any

from assistant.learning.experiment_runner import ExperimentResult


class ExperimentMemory:
    """
    Persistent in-memory experiment history for evolutionary analysis.
    """

    def __init__(self) -> None:
        self._items: list[ExperimentResult] = []
        self._lock = RLock()

    def add(self, result: ExperimentResult) -> None:
        with self._lock:
            self._items.append(result)

    def all(self) -> list[ExperimentResult]:
        with self._lock:
            return list(self._items)

    def latest(self) -> ExperimentResult | None:
        with self._lock:
            if not self._items:
                return None
            return self._items[-1]

    def by_hypothesis(self, hypothesis_id: str) -> list[ExperimentResult]:
        with self._lock:
            return [item for item in self._items if item.hypothesis_id == hypothesis_id]

    def successful(self) -> list[ExperimentResult]:
        with self._lock:
            return [item for item in self._items if item.success]

    def summary(self) -> dict[str, Any]:
        with self._lock:
            total = len(self._items)
            successful = sum(1 for item in self._items if item.success)
            average_delta = (
                round(sum(item.delta for item in self._items) / total, 4)
                if total else 0.0
            )
            return {
                "total_experiments": total,
                "successful_experiments": successful,
                "average_delta": average_delta,
            }
