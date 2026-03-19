from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from assistant.authorization.operation_guard import AuthorizationDecision
from assistant.authorization.permission_models import AuthorizationLevel
from assistant.authorization.role_models import UserRole


class MissionType(str, Enum):
    CHAT = "chat"
    RESEARCH = "research"
    CODING = "coding"
    ANALYSIS = "analysis"
    TOOL_USE = "tool_use"
    MEMORY_QUERY = "memory_query"
    SKILL_CREATION = "skill_creation"
    SYSTEM_MODIFICATION = "system_modification"
    MIXED = "mixed"


class MemoryScope(str, Enum):
    NONE = "none"
    CONVERSATION = "conversation"
    EPISODIC = "episodic"
    PERSISTENT = "persistent"


@dataclass(slots=True, frozen=True)
class NormalizedRequest:
    request_id: str
    session_id: str
    user_id: str
    user_role: UserRole
    source: str
    raw_text: str
    normalized_text: str
    metadata: dict[str, Any]
    approval_granted: bool


@dataclass(slots=True, frozen=True)
class MissionClassification:
    mission_type: MissionType
    confidence: float
    entities: dict[str, Any]
    risk_level: int


@dataclass(slots=True, frozen=True)
class ExecutionPolicy:
    mission_type: MissionType
    selected_agents: list[str]
    allowed_tools: list[str]
    planning_required: bool
    reflection_required: bool
    authorization_level_required: AuthorizationLevel
    memory_scope: MemoryScope
    output_mode: str
    authorization_reason: str
    authorization_scope: str
    authorization_reversible: str


@dataclass(slots=True, frozen=True)
class PlanStep:
    step_id: int
    description: str
    agent_id: str
    requested_tools: list[str]
    expected_output: str


@dataclass(slots=True)
class AgentTask:
    task_id: str
    step_id: int
    agent_id: str
    objective: str
    requested_tools: list[str]
    allowed_tools: list[str]
    expected_output: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True, frozen=True)
class AgentTaskResult:
    task_id: str
    agent_id: str
    success: bool
    content: str
    payload: dict[str, Any]


@dataclass(slots=True, frozen=True)
class ReflectionResult:
    passed: bool
    reviewed_text: str
    notes: list[str]


@dataclass(slots=True, frozen=True)
class MemoryUpdateDecision:
    scope: MemoryScope
    should_persist: bool
    records: list[dict[str, Any]]


@dataclass(slots=True)
class ExecutionContext:
    request: NormalizedRequest
    classification: MissionClassification | None = None
    policy: ExecutionPolicy | None = None
    authorization_decision: AuthorizationDecision | None = None
    plan_steps: list[PlanStep] = field(default_factory=list)
    agent_tasks: list[AgentTask] = field(default_factory=list)
    task_results: list[AgentTaskResult] = field(default_factory=list)
    reflection_result: ReflectionResult | None = None
    memory_update: MemoryUpdateDecision | None = None
    final_response: str | None = None
    output_envelope: dict[str, Any] | None = None
    audit_log: list[str] = field(default_factory=list)

    def add_audit(self, message: str) -> None:
        cleaned = message.strip()
        if not cleaned:
            raise ValueError("Audit message cannot be empty.")
        self.audit_log.append(cleaned)

    def latest_result_for_agent(self, agent_id: str) -> AgentTaskResult | None:
        for result in reversed(self.task_results):
            if result.agent_id == agent_id:
                return result
        return None
