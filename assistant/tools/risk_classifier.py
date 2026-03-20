from __future__ import annotations

from assistant.authorization.permission_models import ApprovalPolicy, AuthorizationLevel
from assistant.tools.tool_models import ToolRiskLevel


class ToolRiskClassifier:
    """
    Maps tool risk into authorization and approval defaults.
    """

    def authorization_level_for(self, risk_level: ToolRiskLevel) -> AuthorizationLevel:
        mapping = {
            ToolRiskLevel.LOW: AuthorizationLevel.LEVEL_1,
            ToolRiskLevel.MEDIUM: AuthorizationLevel.LEVEL_2,
            ToolRiskLevel.HIGH: AuthorizationLevel.LEVEL_3,
            ToolRiskLevel.CRITICAL: AuthorizationLevel.LEVEL_3,
        }
        return mapping[risk_level]

    def approval_policy_for(self, risk_level: ToolRiskLevel, *, mutates_state: bool) -> ApprovalPolicy:
        if risk_level == ToolRiskLevel.CRITICAL:
            return ApprovalPolicy.REQUIRE_OWNER_APPROVAL
        if risk_level == ToolRiskLevel.HIGH or mutates_state:
            return ApprovalPolicy.REQUIRE_OWNER_APPROVAL
        return ApprovalPolicy.AUTO_APPROVE
