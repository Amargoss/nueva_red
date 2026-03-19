from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from assistant.authorization.permission_models import AuthorizationLevel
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


class OperationGuard:
    """
    Centralized authorization gate for sensitive operations.

    Policy:
    - Level 1: always allowed
    - Level 2: always allowed in Sprint 17 core; confirmation handling will be layered later
    - Level 3: only ADMIN_OWNER may approve, and explicit approval must be granted
    """

    def evaluate(
        self,
        *,
        user_role: UserRole,
        required_level: AuthorizationLevel,
        approval_granted: bool,
    ) -> AuthorizationDecision:
        if required_level == AuthorizationLevel.LEVEL_1:
            return AuthorizationDecision(
                allowed=True,
                status=AuthorizationStatus.ALLOWED,
                reason="Level 1 operation allowed.",
                required_level=required_level,
            )

        if required_level == AuthorizationLevel.LEVEL_2:
            return AuthorizationDecision(
                allowed=True,
                status=AuthorizationStatus.ALLOWED,
                reason="Level 2 operation allowed under current execution policy.",
                required_level=required_level,
            )

        if required_level == AuthorizationLevel.LEVEL_3:
            if user_role != UserRole.ADMIN_OWNER:
                return AuthorizationDecision(
                    allowed=False,
                    status=AuthorizationStatus.FORBIDDEN,
                    reason="Level 3 operations can only be approved by the admin owner.",
                    required_level=required_level,
                )

            if not approval_granted:
                return AuthorizationDecision(
                    allowed=False,
                    status=AuthorizationStatus.NEEDS_EXPLICIT_APPROVAL,
                    reason="Level 3 operation requires explicit approval from the admin owner.",
                    required_level=required_level,
                )

            return AuthorizationDecision(
                allowed=True,
                status=AuthorizationStatus.ALLOWED,
                reason="Level 3 operation explicitly approved by the admin owner.",
                required_level=required_level,
            )

        return AuthorizationDecision(
            allowed=False,
            status=AuthorizationStatus.FORBIDDEN,
            reason="Unknown authorization level.",
            required_level=required_level,
        )
