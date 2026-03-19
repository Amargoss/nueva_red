from __future__ import annotations

from assistant.genome.task_genome import TaskGenome
from assistant.planning.heuristics.compare_candidates import CompareCandidatesHeuristic
from assistant.planning.heuristics.divide_and_conquer import DivideAndConquerHeuristic
from assistant.planning.heuristics.iterative_refinement import IterativeRefinementHeuristic
from assistant.planning.heuristics.search_and_verify import SearchAndVerifyHeuristic


class HeuristicSelector:
    """
    Selects the best heuristic set for a given genome.
    """

    def __init__(self) -> None:
        self.divide_and_conquer = DivideAndConquerHeuristic()
        self.search_and_verify = SearchAndVerifyHeuristic()
        self.iterative_refinement = IterativeRefinementHeuristic()
        self.compare_candidates = CompareCandidatesHeuristic()

    def select_names(self, genome: TaskGenome) -> list[str]:
        if genome.suggested_heuristics:
            return list(genome.suggested_heuristics)

        if genome.mission_type == "document_reasoning":
            return ["search_and_verify", "compare_candidates"]

        if len(genome.plan_steps) >= 4:
            return ["divide_and_conquer", "iterative_refinement"]

        return ["iterative_refinement"]

    def apply(self, genome: TaskGenome) -> dict[str, object]:
        selected = self.select_names(genome)
        result: dict[str, object] = {}

        for name in selected:
            if name == "divide_and_conquer":
                result[name] = self.divide_and_conquer.apply(genome.plan_steps)
            elif name == "search_and_verify":
                result[name] = self.search_and_verify.apply(genome.plan_steps)
            elif name == "iterative_refinement":
                result[name] = self.iterative_refinement.apply(genome.plan_steps)
            elif name == "compare_candidates":
                result[name] = self.compare_candidates.apply(genome.plan_steps)

        return result
