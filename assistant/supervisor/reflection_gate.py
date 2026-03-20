from __future__ import annotations

from assistant.orchestration.execution_context import (
    ExecutionContext,
    ReflectionResult,
)
from assistant.reflection.critic import ReflectionEngine


class ReflectionGate:
    """
    Performs reflection over agent outputs when required by policy.
    """

    def __init__(self, critic: ReflectionEngine | None = None) -> None:
        self.critic = critic or ReflectionEngine()

    def review(self, context: ExecutionContext) -> None:
        if context.policy is None or context.classification is None:
            raise RuntimeError("Execution policy must exist before reflection.")

        if not context.policy.reflection_required:
            fallback_text = "\n".join(result.content for result in context.task_results) or context.request.normalized_text
            context.reflection_result = ReflectionResult(
                passed=True,
                reviewed_text=fallback_text,
                notes=["Reflection skipped by policy"],
            )
            context.add_audit("reflection.skipped", reason="policy_disabled")
            return

        if not context.task_results:
            raise RuntimeError("No results to review.")

        combined_text = "\n".join(result.content for result in context.task_results)
        critic_review = self.critic.review(
            mission_type=context.classification.mission_type.value,
            response=combined_text,
            expected_outcome=str(context.plan_metadata.get("expected_outcome") or (context.plan_steps[-1].expected_output if context.plan_steps else "")),
            plan_steps=[step.description for step in context.plan_steps],
            selected_strategy=str(context.plan_metadata.get("selected_strategy", "")),
            partial_outputs=[result.content for result in context.task_results],
        )
        reflection = ReflectionResult(
            passed=critic_review.passed,
            reviewed_text=critic_review.reviewed_text,
            notes=list(critic_review.notes),
        )

        context.reflection_result = reflection
        context.add_audit(
            "reflection.completed",
            reviewed_task_count=len(context.task_results),
            mission_type=context.classification.mission_type.value,
            notes=list(reflection.notes),
        )
