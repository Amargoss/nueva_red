from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class DivideAndConquerResult:
    subproblems: list[str]
    strategy: str = "divide_and_conquer"


class DivideAndConquerHeuristic:
    def apply(self, plan_steps: list[str]) -> DivideAndConquerResult:
        if not plan_steps:
            return DivideAndConquerResult(subproblems=[])

        midpoint = max(1, len(plan_steps) // 2)
        left = " > ".join(plan_steps[:midpoint])
        right = " > ".join(plan_steps[midpoint:]) if midpoint < len(plan_steps) else ""
        subproblems = [item for item in [left, right] if item]
        return DivideAndConquerResult(subproblems=subproblems)
