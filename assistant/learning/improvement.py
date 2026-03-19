from __future__ import annotations

from assistant.learning.experience_store import ExperienceStore


class ImprovementEngine:
    def __init__(self, store: ExperienceStore) -> None:
        self.store = store

    def planner_hints(self) -> list[str]:
        hints = []
        for exp in self.store.all()[-10:]:
            if exp.reward < 0:
                hints.append("Prefer lower-cost skills and run shorter plans.")
            else:
                hints.append("Reuse high-reward strategy templates.")
        return hints[-3:]
