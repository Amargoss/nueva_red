from assistant.authorization.operation_guard import (
    AuthorizationStatus,
    OperationGuard,
)
from assistant.authorization.permission_models import ApprovalPolicy, AuthorizationLevel
from assistant.authorization.role_models import UserRole


def test_level_1_is_allowed_for_normal_user() -> None:
    guard = OperationGuard()

    decision = guard.evaluate(
        user_role=UserRole.USER,
        required_level=AuthorizationLevel.LEVEL_1,
        approval_granted=False,
    )

    assert decision.allowed is True
    assert decision.status == AuthorizationStatus.ALLOWED
    assert decision.required_level == AuthorizationLevel.LEVEL_1


def test_level_2_is_allowed_for_normal_user() -> None:
    guard = OperationGuard()

    decision = guard.evaluate(
        user_role=UserRole.USER,
        required_level=AuthorizationLevel.LEVEL_2,
        approval_granted=False,
    )

    assert decision.allowed is True
    assert decision.status == AuthorizationStatus.ALLOWED
    assert decision.required_level == AuthorizationLevel.LEVEL_2


def test_level_3_is_forbidden_for_non_admin_owner() -> None:
    guard = OperationGuard()

    decision = guard.evaluate(
        user_role=UserRole.ADMIN,
        required_level=AuthorizationLevel.LEVEL_3,
        approval_granted=True,
    )

    assert decision.allowed is False
    assert decision.status == AuthorizationStatus.FORBIDDEN


def test_level_3_requires_explicit_approval_for_admin_owner() -> None:
    guard = OperationGuard()

    decision = guard.evaluate(
        user_role=UserRole.ADMIN_OWNER,
        required_level=AuthorizationLevel.LEVEL_3,
        approval_granted=False,
    )

    assert decision.allowed is False
    assert decision.status == AuthorizationStatus.NEEDS_EXPLICIT_APPROVAL


def test_level_3_is_allowed_for_admin_owner_with_explicit_approval() -> None:
    guard = OperationGuard()

    decision = guard.evaluate(
        user_role=UserRole.ADMIN_OWNER,
        required_level=AuthorizationLevel.LEVEL_3,
        approval_granted=True,
    )

    assert decision.allowed is True
    assert decision.status == AuthorizationStatus.ALLOWED


def test_owner_approval_policy_blocks_non_owner_even_on_lower_level() -> None:
    guard = OperationGuard()

    decision = guard.evaluate(
        user_role=UserRole.ADMIN,
        required_level=AuthorizationLevel.LEVEL_2,
        approval_granted=True,
        approval_policy=ApprovalPolicy.REQUIRE_OWNER_APPROVAL,
        operation_name="python_exec",
    )

    assert decision.allowed is False
    assert decision.status == AuthorizationStatus.FORBIDDEN
    assert decision.approval_policy == ApprovalPolicy.REQUIRE_OWNER_APPROVAL


def test_forbidden_policy_is_rejected_immediately() -> None:
    guard = OperationGuard()

    decision = guard.evaluate(
        user_role=UserRole.ADMIN_OWNER,
        required_level=AuthorizationLevel.LEVEL_1,
        approval_granted=True,
        approval_policy=ApprovalPolicy.FORBIDDEN,
        operation_name="dangerous_tool",
    )

    assert decision.allowed is False
    assert decision.status == AuthorizationStatus.FORBIDDEN
    assert "forbidden" in decision.reason.lower()
