from __future__ import annotations

from dataclasses import dataclass, field

from assistant.planning.planner import Plan


@dataclass(slots=True, frozen=True)
class PlanValidationResult:
    valid: bool
    issues: list[str] = field(default_factory=list)


class PlanValidator:
    def validate(self, plan: Plan) -> PlanValidationResult:
        issues: list[str] = []
        if not plan.steps:
            issues.append("plan requires at least one execution step")
        if not plan.selected_strategy:
            issues.append("plan must include a selected strategy")
        if not plan.rationale:
            issues.append("plan must include rationale")
        return PlanValidationResult(valid=not issues, issues=issues)
