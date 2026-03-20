from __future__ import annotations

from dataclasses import dataclass, field

from assistant.orchestration.execution_context import ExecutionContext


@dataclass(slots=True, frozen=True)
class VerificationResult:
    passed: bool
    completeness_score: float
    missing_requirements: list[str] = field(default_factory=list)
    rationale: str = ""


class VerificationGate:
    def verify(self, context: ExecutionContext) -> None:
        if not context.plan_steps:
            raise RuntimeError("Plan must exist before verification.")

        checks = list(context.plan_metadata.get("verification_checks", []))
        missing: list[str] = []
        completed_step_ids = {result.payload.get("step_id") for result in context.task_results if result.success}
        combined_output = "\n".join(result.content for result in context.task_results)
        intent_text = context.request.normalized_text.lower()
        expected_outcome = str(context.plan_metadata.get("expected_outcome", ""))
        selected_strategy = str(context.plan_metadata.get("selected_strategy", ""))
        reflection_notes = [] if context.reflection_result is None else list(context.reflection_result.notes)

        if "plan_completion" in checks:
            for step in context.plan_steps:
                if step.step_id not in completed_step_ids:
                    missing.append(f"step:{step.step_id}:{step.description}")

        if "intent_alignment" in checks:
            keywords = [token for token in intent_text.split() if len(token) > 3]
            if keywords and not any(keyword in combined_output.lower() for keyword in keywords):
                missing.append("intent_alignment")

        if "expected_outcome" in checks:
            if expected_outcome and expected_outcome not in combined_output:
                missing.append("expected_outcome")

        if "strategy_consistency" in checks:
            if selected_strategy and not any(selected_strategy in note for note in reflection_notes):
                missing.append("strategy_consistency")

        if context.reflection_result is None or not context.reflection_result.passed:
            missing.append("reflection")

        passed_checks = max(0, len(checks) - len({item.split(':')[0] for item in missing}))
        completeness_score = 1.0 if not checks else round(max(0.0, passed_checks / max(1, len(checks))), 2)
        context.verification_result = VerificationResult(
            passed=not missing,
            completeness_score=completeness_score,
            missing_requirements=missing,
            rationale=(
                f"Verification evaluated checks={checks}, intent='{context.request.normalized_text}', "
                f"expected_outcome='{expected_outcome}' and selected_strategy='{selected_strategy}'."
            ),
        )
        context.plan_metadata["observed_latency_ms"] = float(len(context.task_results) * 120)
        context.add_audit(
            "verification.completed",
            passed=context.verification_result.passed,
            completeness_score=context.verification_result.completeness_score,
            missing_requirements=list(context.verification_result.missing_requirements),
        )
