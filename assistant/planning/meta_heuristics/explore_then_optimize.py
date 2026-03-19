from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class ExploreThenOptimizeResult:
    exploration_phase: list[str]
    optimization_phase: list[str]
    strategy: str = "explore_then_optimize"


class ExploreThenOptimizeMetaHeuristic:
    def apply(self, heuristic_names: list[str]) -> ExploreThenOptimizeResult:
        if not heuristic_names:
            return ExploreThenOptimizeResult([], [])

        exploration = heuristic_names[:1]
        optimization = heuristic_names[1:] if len(heuristic_names) > 1 else heuristic_names[:1]

        return ExploreThenOptimizeResult(
            exploration_phase=exploration,
            optimization_phase=optimization,
        )
