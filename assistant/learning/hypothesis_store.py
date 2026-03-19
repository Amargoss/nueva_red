from __future__ import annotations

from threading import RLock

from assistant.learning.hypothesis_models import Hypothesis


class HypothesisStore:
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

    def update_status(self, hypothesis_id: str, status: str) -> bool:
        with self._lock:
            for item in self._items:
                if item.hypothesis_id == hypothesis_id:
                    item.status = status
                    return True
            return False
