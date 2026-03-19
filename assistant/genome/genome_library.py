from __future__ import annotations

from threading import RLock

from assistant.genome.task_genome import TaskGenome


class GenomeLibrary:
    """
    Stores and retrieves task genomes for reuse and comparison.
    """

    def __init__(self) -> None:
        self._items: list[TaskGenome] = []
        self._lock = RLock()

    def add(self, genome: TaskGenome) -> None:
        with self._lock:
            self._items.append(genome)

    def all(self) -> list[TaskGenome]:
        with self._lock:
            return list(self._items)

    def latest(self) -> TaskGenome | None:
        with self._lock:
            if not self._items:
                return None
            return self._items[-1]

    def find_by_mission_type(self, mission_type: str) -> list[TaskGenome]:
        with self._lock:
            return [item for item in self._items if item.mission_type == mission_type]

    def find_by_intent(self, intent: str) -> list[TaskGenome]:
        with self._lock:
            return [item for item in self._items if item.intent == intent]

    def find_by_tag(self, tag: str) -> list[TaskGenome]:
        with self._lock:
            return [item for item in self._items if tag in item.tags]

    def find_similar(self, signature: str) -> list[TaskGenome]:
        with self._lock:
            return [item for item in self._items if item.signature() == signature]
