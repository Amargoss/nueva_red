from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class IterativeRefinementResult:
    refinement_rounds: list[str]
    strategy: str = "iterative_refinement"


class IterativeRefinementHeuristic:
    def apply(self, plan_steps: list[str]) -> IterativeRefinementResult:
        rounds = [f"round_{index + 1}:{step}" for index, step in enumerate(plan_steps)]
        return IterativeRefinementResult(refinement_rounds=rounds)
