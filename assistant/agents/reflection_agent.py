from __future__ import annotations

from assistant.learning.reflection import ReflectionEngine


class ReflectionAgent:
    def __init__(self) -> None:
        self.engine = ReflectionEngine()

    def run(self, query: str, result: dict) -> str:
        return self.engine.reflect(query, result)
