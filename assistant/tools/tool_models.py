from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable

from assistant.authorization.permission_models import ApprovalPolicy, AuthorizationLevel
from assistant.tools.contracts import ToolContract


class ToolRiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass(slots=True, frozen=True)
class ToolDefinition:
    name: str
    handler: Callable[..., Any]
    description: str
    input_contract: ToolContract
    output_contract: ToolContract | None
    risk_level: ToolRiskLevel
    approval_policy: ApprovalPolicy
    required_authorization_level: AuthorizationLevel
    audit_payload_fields: tuple[str, ...] = field(default_factory=tuple)
    mutates_state: bool = False
