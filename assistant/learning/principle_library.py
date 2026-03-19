from __future__ import annotations

from dataclasses import dataclass, field
from threading import RLock
from time import time
from typing import Any

from assistant.learning.theory_engine import Theory


@dataclass(slots=True)
class Principle:
    principle_id: str
    statement: str
    source_theory_id: str
    scope: str
    confidence: float
    tags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    created_at: float = field(default_factory=time)


class PrincipleLibrary:
    """
    Stores reusable principles abstracted from theories.
    """

    def __init__(self) -> None:
        self._items: list[Principle] = []
        self._lock = RLock()

    def extract_from_theory(self, theory: Theory) -> list[Principle]:
        extracted: list[Principle] = []

        for index, statement in enumerate(theory.principles, start=1):
            extracted.append(
                Principle(
                    principle_id=f"{theory.theory_id}-p{index}",
                    statement=statement,
                    source_theory_id=theory.theory_id,
                    scope=theory.scope,
                    confidence=theory.confidence,
                    tags=[theory.scope],
                    metadata={"theory_title": theory.title},
                )
            )

        return extracted

    def add(self, principle: Principle) -> None:
        with self._lock:
            self._items.append(principle)

    def all(self) -> list[Principle]:
        with self._lock:
            return list(self._items)

    def by_scope(self, scope: str) -> list[Principle]:
        with self._lock:
            return [item for item in self._items if item.scope == scope]
