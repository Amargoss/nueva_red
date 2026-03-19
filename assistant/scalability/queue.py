from __future__ import annotations

from dataclasses import dataclass, field
import time
from collections import deque


@dataclass
class Task:
    idempotency_key: str
    payload: dict
    retries: int = 0
    created_at: float = field(default_factory=time.time)


class InMemoryTaskQueue:
    def __init__(self) -> None:
        self._queue: deque[Task] = deque()
        self._processed: set[str] = set()

    def enqueue(self, task: Task) -> bool:
        if task.idempotency_key in self._processed:
            return False
        self._queue.append(task)
        return True

    def dequeue(self) -> Task | None:
        if not self._queue:
            return None
        return self._queue.popleft()

    def mark_processed(self, task: Task) -> None:
        self._processed.add(task.idempotency_key)
