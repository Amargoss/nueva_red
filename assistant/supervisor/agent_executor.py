from __future__ import annotations

from assistant.orchestration.execution_context import (
    AgentTaskResult,
    ExecutionContext,
)


class AgentExecutor:
    """
    Executes AgentTasks.

    In this phase execution is simulated.
    Real agent routing will be integrated later.
    """

    def execute(self, context: ExecutionContext) -> None:

        if not context.agent_tasks:
            raise RuntimeError("No tasks available for execution.")

        results: list[AgentTaskResult] = []

        for task in context.agent_tasks:

            result = AgentTaskResult(
                task_id=task.task_id,
                agent_id=task.agent_id,
                success=True,
                content=f"{task.agent_id} completed task",
                payload={"objective": task.objective},
            )

            results.append(result)

        context.task_results.extend(results)
        context.add_audit("agents.executed")
