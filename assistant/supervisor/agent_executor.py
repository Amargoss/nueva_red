from __future__ import annotations

from assistant.agents.contracts import AgentExecutionInput, AgentWorker
from assistant.agents.registry import build_default_agent_registry
from assistant.orchestration.execution_context import (
    AgentTaskResult,
    ExecutionContext,
)


class AgentExecutor:
    """Executes delegated tasks through specialized agent workers under supervisor control."""

    def __init__(self, agent_registry: dict[str, AgentWorker] | None = None) -> None:
        self.agent_registry = agent_registry or build_default_agent_registry()

    def execute(self, context: ExecutionContext) -> None:
        if not context.agent_tasks:
            raise RuntimeError("No tasks available for execution.")

        existing_task_ids = {result.task_id for result in context.task_results}
        results: list[AgentTaskResult] = []

        for task in context.agent_tasks:
            if task.task_id in existing_task_ids:
                continue
            forced_failure = bool(task.metadata.get("force_fail"))
            worker = self.agent_registry.get(task.agent_id, self.agent_registry["conversation_agent"])
            prior_results = [
                result.payload.get("structured_result")
                for result in context.task_results + results
                if result.success and result.payload.get("structured_result")
            ]
            execution_input = AgentExecutionInput(
                task_id=task.task_id,
                step_id=task.step_id,
                objective=task.objective,
                expected_output=task.expected_output,
                normalized_request=context.request.normalized_text,
                requested_tools=tuple(task.requested_tools),
                context_hints={
                    "role": task.role,
                    "allowed_tools": list(task.allowed_tools),
                    "dependencies": list(task.depends_on),
                    "prior_results": prior_results,
                },
            )

            if forced_failure:
                result = AgentTaskResult(
                    task_id=task.task_id,
                    agent_id=task.agent_id,
                    role=task.role,
                    success=False,
                    content=f"{task.agent_id} failed '{task.objective}' for request '{context.request.normalized_text}'",
                    payload={
                        "objective": task.objective,
                        "step_id": task.step_id,
                        "expected_output": task.expected_output,
                        "structured_result": None,
                    },
                )
            else:
                structured_result = worker.run(execution_input)
                evidence = structured_result.get("evidence", [])
                artifacts = structured_result.get("artifacts", [])
                handoff = structured_result.get("handoff")
                semantic_content = (
                    f"{task.agent_id}[{task.role}] completed '{task.objective}' for request "
                    f"'{context.request.normalized_text}' with outcome {task.expected_output}. "
                    f"summary={structured_result.get('summary')} evidence={evidence} artifacts={artifacts} handoff={handoff}"
                )
                result = AgentTaskResult(
                    task_id=task.task_id,
                    agent_id=task.agent_id,
                    role=task.role,
                    success=True,
                    content=semantic_content,
                    payload={
                        "objective": task.objective,
                        "step_id": task.step_id,
                        "expected_output": task.expected_output,
                        "structured_result": structured_result,
                    },
                )

            results.append(result)
            context.add_audit(
                "agent.executed",
                agent_id=task.agent_id,
                role=task.role,
                step_id=task.step_id,
                success=result.success,
            )

        context.task_results.extend(results)
        context.add_audit("agents.executed", executed_count=len(results))
