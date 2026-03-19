from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from time import time
from typing import Any


@dataclass(slots=True)
class QueueJob:
    job_id: str
    job_type: str
    payload: dict[str, Any]
    created_at: float = field(default_factory=time)


class WorkQueue:
    """
    Simple FIFO queue for rollout/evolution jobs.
    """

    def __init__(self) -> None:
        self._queue: deque[QueueJob] = deque()

    def push(self, job: QueueJob) -> None:
        self._queue.append(job)

    def pop(self) -> QueueJob | None:
        if not self._queue:
            return None
        return self._queue.popleft()

    def size(self) -> int:
        return len(self._queue)

    def all(self) -> list[QueueJob]:
        return list(self._queue)
