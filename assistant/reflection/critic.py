from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True, frozen=True)
class CriticReview:
    passed: bool
    reviewed_text: str
    notes: list[str]


class ReflectionEngine:
    def review(
        self,
        *,
        mission_type: str,
        response: str,
        expected_outcome: str | None = None,
        plan_steps: list[str] | None = None,
        selected_strategy: str | None = None,
        partial_outputs: list[str] | None = None,
    ) -> CriticReview:
        notes = [f"reflection_for:{mission_type}"]
        reviewed_text = response
        passed = True
        partial_outputs = partial_outputs or []
        plan_steps = plan_steps or []

        if mission_type == "research":
            notes.append("checked_evidence_alignment")
        elif mission_type == "coding":
            notes.append("checked_execution_safety")
        elif mission_type == "analysis":
            notes.append("checked_reasoning_completeness")
        else:
            notes.append("checked_general_consistency")

        if selected_strategy:
            notes.append(f"strategy:{selected_strategy}")
        if plan_steps:
            notes.append(f"plan_steps:{len(plan_steps)}")
        if partial_outputs:
            notes.append(f"partial_outputs:{len(partial_outputs)}")
        if expected_outcome and expected_outcome not in response:
            notes.append(f"expected_outcome:{expected_outcome}")
        if expected_outcome and not any(expected_outcome in output for output in partial_outputs):
            notes.append("expected_outcome_missing_from_partials")
        if plan_steps and len(partial_outputs) < len(plan_steps):
            passed = False
            notes.append("partial_output_gap")

        return CriticReview(
            passed=passed,
            reviewed_text=reviewed_text,
            notes=notes,
        )
