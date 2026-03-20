from __future__ import annotations

from assistant.authorization.operation_guard import OperationGuard
from assistant.orchestration.execution_context import ExecutionContext


class AuthorizationGate:
    """
    Applies authorization policy before execution.
    """

    def __init__(self) -> None:
        self.guard = OperationGuard()

    def evaluate(self, context: ExecutionContext) -> None:
        if context.policy is None:
            raise RuntimeError("Execution policy must exist before authorization.")

        decision = self.guard.evaluate(
            user_role=context.request.user_role,
            required_level=context.policy.authorization_level_required,
            approval_granted=context.request.approval_granted,
        )

        context.authorization_decision = decision
        context.requires_approval = decision.status.value == "needs_explicit_approval"
        context.add_audit(
            "authorization.checked",
            allowed=decision.allowed,
            status=decision.status.value,
            required_level=decision.required_level.value,
        )

    def check(self, context: ExecutionContext) -> None:
        self.evaluate(context)
