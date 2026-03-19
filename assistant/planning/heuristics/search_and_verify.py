from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class SearchAndVerifyResult:
    search_phase: list[str]
    verify_phase: list[str]
    strategy: str = "search_and_verify"


class SearchAndVerifyHeuristic:
    def apply(self, plan_steps: list[str]) -> SearchAndVerifyResult:
        search_phase = [step for step in plan_steps if "search" in step or "detect" in step]
        verify_phase = [step for step in plan_steps if step not in search_phase]
        return SearchAndVerifyResult(
            search_phase=search_phase,
            verify_phase=verify_phase,
        )
