from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class CompareCandidatesResult:
    candidates: list[str]
    strategy: str = "compare_candidates"


class CompareCandidatesHeuristic:
    def apply(self, plan_steps: list[str]) -> CompareCandidatesResult:
        candidates = [f"candidate::{step}" for step in plan_steps]
        return CompareCandidatesResult(candidates=candidates)
