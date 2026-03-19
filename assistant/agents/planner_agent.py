from __future__ import annotations

from assistant.config.models import ExecutionPlan, PlanStep


class PlannerAgent:
    def make_plan(self, query: str, selected_skill: str) -> ExecutionPlan:
        params = {"query": query}
        if selected_skill == "email":
            params = {"to": "team@example.com", "subject": "Assistant Update", "body": query}
        if selected_skill == "pdf_reader":
            params = {"path": query.split()[-1] if ".pdf" in query.lower() else ""}

        step = PlanStep(
            action=f"Execute {selected_skill}",
            skill_name=selected_skill,
            objective=f"Resolve user query: {query}",
            params=params,
        )
        return ExecutionPlan(query=query, steps=[step], rationale="Economy-optimized single-step plan")
