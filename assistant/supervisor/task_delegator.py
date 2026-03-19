from __future__ import annotations

import uuid

from assistant.orchestration.execution_context import (
    AgentTask,
    ExecutionContext,
)


class TaskDelegator:
    """
    Converts PlanSteps into executable AgentTasks.
    """

    def delegate(self, context: ExecutionContext) -> None:

        if not context.plan_steps:
            raise RuntimeError("Plan must exist before delegating tasks.")

        tasks: list[AgentTask] = []

        for step in context.plan_steps:

            task = AgentTask(
                task_id=str(uuid.uuid4()),
                step_id=step.step_id,
                agent_id=step.agent_id,
                objective=step.description,
                requested_tools=step.requested_tools,
                allowed_tools=context.policy.allowed_tools if context.policy else [],
                expected_output=step.expected_output,
            )

            tasks.append(task)

        context.agent_tasks = tasks
        context.add_audit("tasks.delegated")
