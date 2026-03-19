from __future__ import annotations

from collections import defaultdict


class CausalGraph:
    def __init__(self) -> None:
        self.edges = defaultdict(list)

    def add_relation(self, cause: str, effect: str) -> None:
        self.edges[cause].append(effect)

    def infer_effects(self, action: str) -> list[str]:
        return self.edges.get(action, [])
