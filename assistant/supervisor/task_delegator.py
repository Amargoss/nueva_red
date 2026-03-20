from __future__ import annotations

import uuid

from assistant.agents.registry import build_capability_catalog
from assistant.orchestration.execution_context import (
    AgentTask,
    ExecutionContext,
)


class TaskDelegator:
    """Converts plan steps into executable agent tasks using capability-based matching."""

    def __init__(self, capability_catalog: dict[str, tuple] | None = None) -> None:
        self.capability_catalog = capability_catalog or build_capability_catalog()

    def delegate(self, context: ExecutionContext) -> None:
        if not context.plan_steps:
            raise RuntimeError("Plan must exist before delegating tasks.")

        tasks: list[AgentTask] = []
        available_agents = list(context.policy.selected_agents) if context.policy else ["conversation_agent"]
        prior_task_id: str | None = None
        prior_agent_id: str | None = None

        for step in context.plan_steps:
            selected_agent, selected_role = self._select_agent_for_step(
                description=step.description,
                expected_output=step.expected_output,
                mission_type=context.classification.mission_type.value if context.classification else "unknown",
                available_agents=available_agents,
                prior_agent_id=prior_agent_id,
            )
            depends_on = [prior_task_id] if prior_task_id and selected_agent == "conversation_agent" else []
            task = AgentTask(
                task_id=str(uuid.uuid4()),
                step_id=step.step_id,
                agent_id=selected_agent,
                role=selected_role,
                objective=step.description,
                requested_tools=step.requested_tools,
                allowed_tools=context.policy.allowed_tools if context.policy else [],
                expected_output=step.expected_output,
                depends_on=depends_on,
                metadata={
                    "step_id": step.step_id,
                    "mission_type": context.classification.mission_type.value if context.classification else "unknown",
                },
            )
            tasks.append(task)
            prior_task_id = task.task_id
            prior_agent_id = task.agent_id

        context.agent_tasks = tasks
        context.add_audit(
            "tasks.delegated",
            task_count=len(tasks),
            agent_ids=[task.agent_id for task in tasks],
            roles=[task.role for task in tasks],
        )

    def _select_agent_for_step(
        self,
        *,
        description: str,
        expected_output: str,
        mission_type: str,
        available_agents: list[str],
        prior_agent_id: str | None,
    ) -> tuple[str, str]:
        text = description.lower()
        best_agent = available_agents[0] if available_agents else "conversation_agent"
        best_role = "worker"
        best_score = float("-inf")

        for agent_id in available_agents:
            for capability in self.capability_catalog.get(agent_id, ()):
                score = 0.0
                if mission_type in capability.mission_types:
                    score += 5.0
                keyword_hits = sum(1 for keyword in capability.task_keywords if keyword in text)
                score += float(keyword_hits * 2)
                if expected_output in capability.expected_outputs:
                    score += 3.0
                if prior_agent_id and prior_agent_id in capability.handoff_targets:
                    score += 1.5
                if capability.role == "synthesizer" and any(keyword in text for keyword in ("summarize", "respond", "final")):
                    score += 2.5
                if capability.role != "synthesizer" and not any(keyword in text for keyword in ("summarize", "respond", "final")):
                    score += 2.0
                if capability.role == "researcher" and mission_type == "research":
                    score += 1.0
                if capability.role == "implementer" and mission_type == "coding":
                    score += 1.0
                if capability.role == "operator" and mission_type in {"tool_use", "system_modification"}:
                    score += 1.0
                if prior_agent_id == agent_id:
                    score += 0.5
                if score > best_score:
                    best_score = score
                    best_agent = agent_id
                    best_role = capability.role

        return best_agent, best_role
