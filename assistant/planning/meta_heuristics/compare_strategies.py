from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class CompareStrategiesResult:
    candidate_strategies: list[str]
    strategy: str = "compare_strategies"


class CompareStrategiesMetaHeuristic:
    def apply(self, heuristic_names: list[str]) -> CompareStrategiesResult:
        return CompareStrategiesResult(candidate_strategies=list(heuristic_names))
