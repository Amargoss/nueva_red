from __future__ import annotations

from assistant.genome.genome_library import GenomeLibrary
from assistant.orchestration.execution_context import (
    ExecutionContext,
    PlanStep,
)
from assistant.planning.mock_planner_provider import MockPlanner
from assistant.planning.planner import GenomeAwarePlanner, Plan
from assistant.planning.plan_validator import PlanValidator


class MissionPlanner:
    """Generates comparative plans, semantic replans and records planning outcomes."""

    def __init__(self, comparative_planner: GenomeAwarePlanner | None = None, plan_validator: PlanValidator | None = None) -> None:
        self.comparative_planner = comparative_planner or GenomeAwarePlanner(
            base_planner=MockPlanner(),
            genome_library=GenomeLibrary(),
        )
        self.plan_validator = plan_validator or PlanValidator()

    def build_plan(self, context: ExecutionContext) -> None:
        if context.policy is None or context.classification is None:
            raise RuntimeError("Execution policy and classification must exist before planning.")

        plan = self.comparative_planner.plan(
            intent=context.classification.mission_type.value,
            entities={**context.classification.entities, "raw_text": context.request.normalized_text},
        )
        self._apply_plan(context, plan, audit_event="planner.plan_created")

    def replan_if_needed(self, context: ExecutionContext) -> bool:
        failures = [result for result in context.task_results if not result.success]
        if not failures or not context.plan_steps or context.classification is None:
            return False

        current_strategy = str(context.plan_metadata.get("selected_strategy", ""))
        failed_step_descriptions = [
            step.description
            for step in context.plan_steps
            if any(result.payload.get("step_id") == step.step_id for result in failures)
        ]
        self.comparative_planner.record_execution_feedback(
            strategy_name=current_strategy or "unknown",
            mission_type=context.classification.mission_type.value,
            success=False,
            latency_ms=float(len(failures) * 250),
        )
        plan = self.comparative_planner.plan(
            intent=context.classification.mission_type.value,
            entities={
                **context.classification.entities,
                "raw_text": context.request.normalized_text,
                "failure_context": failed_step_descriptions,
                "excluded_strategies": [current_strategy] if current_strategy else [],
                "replan_count": int(context.plan_metadata.get("replan_count", 0)) + 1,
            },
        )
        self._apply_plan(context, plan, audit_event="planner.replanned")
        return True

    def record_execution_outcome(self, context: ExecutionContext) -> None:
        if context.classification is None or context.verification_result is None:
            return
        strategy_name = str(context.plan_metadata.get("selected_strategy", "unknown"))
        latency_ms = float(context.plan_metadata.get("observed_latency_ms", len(context.task_results) * 120))
        self.comparative_planner.record_execution_feedback(
            strategy_name=strategy_name,
            mission_type=context.classification.mission_type.value,
            success=context.verification_result.passed,
            latency_ms=latency_ms,
        )

    def _apply_plan(self, context: ExecutionContext, plan: Plan, *, audit_event: str) -> None:
        validation = self.plan_validator.validate(plan)
        if not validation.valid:
            raise RuntimeError(f"Invalid plan: {validation.issues}")
        expected_outcome = next(
            (candidate.expected_outcome for candidate in plan.candidates if candidate.strategy_name == plan.selected_strategy),
            "agent_result",
        )
        context.plan_steps = self._to_plan_steps(context, plan.steps, expected_outcome=expected_outcome)
        context.plan_metadata = {
            "selected_strategy": plan.selected_strategy,
            "candidate_count": len(plan.candidates),
            "rationale": plan.rationale,
            "verification_checks": [criterion.name for criterion in plan.verification_checks],
            "expected_outcome": expected_outcome,
            "fallback_steps": list(plan.fallback_steps),
            "replan_count": plan.replan_count,
            "candidate_rationales": {candidate.strategy_name: candidate.rationale for candidate in plan.candidates},
        }
        context.add_audit(
            audit_event,
            selected_strategy=plan.selected_strategy,
            candidate_count=len(plan.candidates),
            rationale=plan.rationale,
            replan_count=plan.replan_count,
        )

    def _to_plan_steps(self, context: ExecutionContext, steps: list[str], *, expected_outcome: str) -> list[PlanStep]:
        primary_agent = context.policy.selected_agents[0] if context.policy and context.policy.selected_agents else "conversation_agent"
        return [
            PlanStep(
                step_id=index,
                description=step,
                agent_id=primary_agent,
                requested_tools=context.policy.allowed_tools if context.policy else [],
                expected_output=expected_outcome,
            )
            for index, step in enumerate(steps, start=1)
        ]
