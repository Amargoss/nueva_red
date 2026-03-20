from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from assistant.authorization.permission_models import ApprovalPolicy, AuthorizationLevel
from assistant.authorization.role_models import UserRole


class AuthorizationStatus(str, Enum):
    ALLOWED = "allowed"
    NEEDS_EXPLICIT_APPROVAL = "needs_explicit_approval"
    FORBIDDEN = "forbidden"


@dataclass(slots=True, frozen=True)
class AuthorizationDecision:
    allowed: bool
    status: AuthorizationStatus
    reason: str
    required_level: AuthorizationLevel
    approval_policy: ApprovalPolicy = ApprovalPolicy.AUTO_APPROVE
    metadata: dict[str, Any] = field(default_factory=dict)


class OperationGuard:
    """
    Centralized authorization gate for sensitive operations.
    """

    def evaluate(
        self,
        *,
        user_role: UserRole,
        required_level: AuthorizationLevel,
        approval_granted: bool,
        approval_policy: ApprovalPolicy = ApprovalPolicy.AUTO_APPROVE,
        operation_name: str = "operation",
        risk_level: str | None = None,
        mutates_state: bool = False,
    ) -> AuthorizationDecision:
        metadata = {
            "operation_name": operation_name,
            "risk_level": risk_level,
            "mutates_state": mutates_state,
            "suggestion": "Proceed within policy constraints.",
            "next_step": "Continue with the allowed operation.",
        }

        if approval_policy == ApprovalPolicy.FORBIDDEN:
            return AuthorizationDecision(
                allowed=False,
                status=AuthorizationStatus.FORBIDDEN,
                reason=f"{operation_name} is forbidden by approval policy.",
                required_level=required_level,
                approval_policy=approval_policy,
                metadata={
                    **metadata,
                    "suggestion": "Remove the operation or replace it with an allowed one.",
                    "next_step": "Choose a lower-risk approved action.",
                },
            )

        if required_level == AuthorizationLevel.LEVEL_3:
            return self._owner_approval_decision(
                user_role=user_role,
                required_level=required_level,
                approval_granted=approval_granted,
                approval_policy=approval_policy,
                operation_name=operation_name,
                metadata=metadata,
            )

        if approval_policy == ApprovalPolicy.REQUIRE_OWNER_APPROVAL:
            return self._owner_approval_decision(
                user_role=user_role,
                required_level=required_level,
                approval_granted=approval_granted,
                approval_policy=approval_policy,
                operation_name=operation_name,
                metadata=metadata,
            )

        if required_level == AuthorizationLevel.LEVEL_1:
            return AuthorizationDecision(
                allowed=True,
                status=AuthorizationStatus.ALLOWED,
                reason=f"{operation_name} allowed at authorization level 1.",
                required_level=required_level,
                approval_policy=approval_policy,
                metadata=metadata,
            )

        if required_level == AuthorizationLevel.LEVEL_2:
            return AuthorizationDecision(
                allowed=True,
                status=AuthorizationStatus.ALLOWED,
                reason=f"{operation_name} allowed at authorization level 2 under current policy.",
                required_level=required_level,
                approval_policy=approval_policy,
                metadata=metadata,
            )

        return AuthorizationDecision(
            allowed=False,
            status=AuthorizationStatus.FORBIDDEN,
            reason=f"{operation_name} has an unknown authorization level.",
            required_level=required_level,
            approval_policy=approval_policy,
            metadata={
                **metadata,
                "suggestion": "Review the operation configuration.",
                "next_step": "Set a valid authorization level before retrying.",
            },
        )

    def _owner_approval_decision(
        self,
        *,
        user_role: UserRole,
        required_level: AuthorizationLevel,
        approval_granted: bool,
        approval_policy: ApprovalPolicy,
        operation_name: str,
        metadata: dict[str, Any],
    ) -> AuthorizationDecision:
        if not user_role.can_grant_sensitive_approval():
            return AuthorizationDecision(
                allowed=False,
                status=AuthorizationStatus.FORBIDDEN,
                reason=f"{operation_name} requires admin owner authority.",
                required_level=required_level,
                approval_policy=approval_policy,
                metadata={
                    **metadata,
                    "suggestion": "Use an admin-owner account or request elevation.",
                    "next_step": "Retry once the owner is handling the action.",
                },
            )

        if not approval_granted:
            return AuthorizationDecision(
                allowed=False,
                status=AuthorizationStatus.NEEDS_EXPLICIT_APPROVAL,
                reason=f"{operation_name} requires explicit admin owner approval.",
                required_level=required_level,
                approval_policy=approval_policy,
                metadata={
                    **metadata,
                    "suggestion": "Grant explicit approval for this action.",
                    "next_step": "Retry with approval_granted=True after review.",
                },
            )

        return AuthorizationDecision(
            allowed=True,
            status=AuthorizationStatus.ALLOWED,
            reason=f"{operation_name} explicitly approved by the admin owner.",
            required_level=required_level,
            approval_policy=approval_policy,
            metadata=metadata,
        )
