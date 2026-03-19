from __future__ import annotations

from assistant.orchestration.execution_context import (
    ExecutionContext,
    PlanStep,
)


class MissionPlanner:
    """
    Generates a simple execution plan from ExecutionPolicy.
    """

    def build_plan(self, context: ExecutionContext) -> None:

        if context.policy is None:
            raise RuntimeError("Execution policy must exist before planning.")

        steps: list[PlanStep] = []

        for index, agent in enumerate(context.policy.selected_agents, start=1):

            steps.append(
                PlanStep(
                    step_id=index,
                    description=f"Execute task with {agent}",
                    agent_id=agent,
                    requested_tools=context.policy.allowed_tools,
                    expected_output="agent_result",
                )
            )

        context.plan_steps = steps
        context.add_audit("planner.plan_created")
