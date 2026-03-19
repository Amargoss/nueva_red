from __future__ import annotations

from assistant.genome.task_genome import TaskGenome
from assistant.learning.theory_engine import Theory
from assistant.planning.meta_heuristics.compare_strategies import CompareStrategiesMetaHeuristic
from assistant.planning.meta_heuristics.explore_then_optimize import ExploreThenOptimizeMetaHeuristic


class MetaHeuristicSelector:
    """
    Chooses how to choose heuristics.
    """

    def __init__(self) -> None:
        self.explore_then_optimize = ExploreThenOptimizeMetaHeuristic()
        self.compare_strategies = CompareStrategiesMetaHeuristic()

    def select(self, *, genome: TaskGenome, theories: list[Theory]) -> str:
        if len(genome.suggested_heuristics) >= 3:
            return "compare_strategies"

        if any(theory.scope == "plan_optimization" for theory in theories):
            return "explore_then_optimize"

        return "explore_then_optimize"

    def apply(self, *, genome: TaskGenome, theories: list[Theory]) -> object:
        selected = self.select(genome=genome, theories=theories)

        if selected == "compare_strategies":
            return self.compare_strategies.apply(genome.suggested_heuristics)

        return self.explore_then_optimize.apply(genome.suggested_heuristics)
