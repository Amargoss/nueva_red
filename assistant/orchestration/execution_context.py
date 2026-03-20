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
class MissionClassificationResult:
    mission_type: MissionType
    confidence: float
    entities: dict[str, Any]
    risk_level: int
    reasoning_trace: list[str] = field(default_factory=list)


MissionClassification = MissionClassificationResult


@dataclass(slots=True, frozen=True)
class ExecutionPolicyDecision:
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


ExecutionPolicy = ExecutionPolicyDecision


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
    role: str
    objective: str
    requested_tools: list[str]
    allowed_tools: list[str]
    expected_output: str
    depends_on: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True, frozen=True)
class AgentTaskResult:
    task_id: str
    agent_id: str
    role: str
    success: bool
    content: str
    payload: dict[str, Any]


@dataclass(slots=True, frozen=True)
class ReflectionResult:
    passed: bool
    reviewed_text: str
    notes: list[str]


@dataclass(slots=True, frozen=True)
class VerificationResult:
    passed: bool
    completeness_score: float
    missing_requirements: list[str]
    rationale: str


@dataclass(slots=True, frozen=True)
class ToolExecutionRequest:
    request_id: str
    tool_name: str
    invoked_by: str
    input_payload: dict[str, Any]
    risk_level: int
    authorization_context: dict[str, Any]
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True, frozen=True)
class ToolExecutionResult:
    success: bool
    tool_name: str
    result: Any | None
    error_code: str | None
    error_message: str | None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True, frozen=True)
class MemoryWriteDecision:
    scope: MemoryScope
    should_persist: bool
    records: list[dict[str, Any]]
    reason: str = ""


MemoryUpdateDecision = MemoryWriteDecision


@dataclass(slots=True, frozen=True)
class AuditEntry:
    event: str
    details: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class ExecutionContext:
    request: NormalizedRequest
    classification: MissionClassificationResult | None = None
    policy: ExecutionPolicyDecision | None = None
    authorization_decision: AuthorizationDecision | None = None
    plan_steps: list[PlanStep] = field(default_factory=list)
    plan_metadata: dict[str, Any] = field(default_factory=dict)
    agent_tasks: list[AgentTask] = field(default_factory=list)
    task_results: list[AgentTaskResult] = field(default_factory=list)
    reflection_result: ReflectionResult | None = None
    verification_result: VerificationResult | None = None
    memory_update: MemoryWriteDecision | None = None
    retrieved_memories: list[dict[str, Any]] = field(default_factory=list)
    profile_preferences: dict[str, str] = field(default_factory=dict)
    conversation_context: list[dict[str, Any]] = field(default_factory=list)
    strategic_hint: dict[str, Any] | None = None
    tool_requests: list[ToolExecutionRequest] = field(default_factory=list)
    tool_results: list[ToolExecutionResult] = field(default_factory=list)
    assembled_result: dict[str, Any] | None = None
    final_response: str | None = None
    output_envelope: dict[str, Any] | None = None
    audit_log: list[str] = field(default_factory=list)
    audit_entries: list[AuditEntry] = field(default_factory=list)
    memory_write_allowed: bool = False
    tool_execution_allowed: bool = False
    requires_confirmation: bool = False
    requires_approval: bool = False

    def add_audit(self, message: str, **details: Any) -> None:
        cleaned = message.strip()
        if not cleaned:
            raise ValueError("Audit message cannot be empty.")
        self.audit_log.append(cleaned)
        self.audit_entries.append(AuditEntry(event=cleaned, details=details))

    def latest_result_for_agent(self, agent_id: str) -> AgentTaskResult | None:
        for result in reversed(self.task_results):
            if result.agent_id == agent_id:
                return result
        return None
