from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol


@dataclass(slots=True, frozen=True)
class AgentCapability:
    role: str
    mission_types: tuple[str, ...]
    task_keywords: tuple[str, ...] = ()
    expected_outputs: tuple[str, ...] = ()
    handoff_targets: tuple[str, ...] = ()


@dataclass(slots=True, frozen=True)
class AgentExecutionInput:
    task_id: str
    step_id: int
    objective: str
    expected_output: str
    normalized_request: str
    requested_tools: tuple[str, ...] = ()
    context_hints: dict[str, object] = field(default_factory=dict)


class AgentWorker(Protocol):
    agent_id: str
    capabilities: tuple[AgentCapability, ...]

    def run(self, execution_input: AgentExecutionInput) -> dict[str, object]:
        ...
