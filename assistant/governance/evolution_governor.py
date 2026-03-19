from __future__ import annotations

from dataclasses import dataclass

from assistant.governance.change_approval import ApprovalRequest, ChangeApprovalManager
from assistant.governance.deployment_guard import DeploymentGuard, DeploymentGuardDecision
from assistant.governance.evolution_authorization import EvolutionAuthorization, EvolutionAuthorizationDecision
from assistant.governance.evolution_policy import EvolutionPolicy, EvolutionPolicyDecision
from assistant.skills.marketplace.candidate_models import SkillCandidate, SkillVersion


@dataclass(slots=True)
class EvolutionGovernorResult:
    policy_decision: EvolutionPolicyDecision
    authorization_decision: EvolutionAuthorizationDecision
    guard_decision: DeploymentGuardDecision | None
    approval_request: ApprovalRequest | None
    allowed_to_proceed: bool


class EvolutionGovernor:
    """
    Governs whether an evolutionary change may proceed.
    """

    def __init__(
        self,
        *,
        policy: EvolutionPolicy | None = None,
        authorization: EvolutionAuthorization | None = None,
        approval_manager: ChangeApprovalManager | None = None,
        deployment_guard: DeploymentGuard | None = None,
    ) -> None:
        self.policy = policy or EvolutionPolicy()
        self.authorization = authorization or EvolutionAuthorization()
        self.approval_manager = approval_manager or ChangeApprovalManager()
        self.deployment_guard = deployment_guard or DeploymentGuard()

    def evaluate(
        self,
        *,
        actor_role: str,
        authorization_level: str,
        candidate: SkillCandidate,
        version: SkillVersion,
        fitness_score: float,
        target_scope: str,
        target_node_count: int,
    ) -> EvolutionGovernorResult:
        policy_decision = self.policy.evaluate_candidate(
            candidate=candidate,
            fitness_score=fitness_score,
            target_scope=target_scope,
        )

        authorization_decision = self.authorization.authorize(
            actor_role=actor_role,
            level=authorization_level,
        )

        if policy_decision.blocked or not authorization_decision.allowed:
            return EvolutionGovernorResult(
                policy_decision=policy_decision,
                authorization_decision=authorization_decision,
                guard_decision=None,
                approval_request=None,
                allowed_to_proceed=False,
            )

        approval_request = None
        if policy_decision.requires_approval:
            approval_request = self.approval_manager.request_approval(
                candidate_id=candidate.candidate_id,
                requested_change=f"{target_scope}_deployment",
                requested_by=actor_role,
                target_scope=target_scope,
                reason=policy_decision.reason,
                metadata={"fitness_score": fitness_score},
            )
            return EvolutionGovernorResult(
                policy_decision=policy_decision,
                authorization_decision=authorization_decision,
                guard_decision=None,
                approval_request=approval_request,
                allowed_to_proceed=False,
            )

        guard_decision = self.deployment_guard.evaluate(
            candidate=candidate,
            version=version,
            target_node_count=target_node_count,
            fitness_score=fitness_score,
        )

        return EvolutionGovernorResult(
            policy_decision=policy_decision,
            authorization_decision=authorization_decision,
            guard_decision=guard_decision,
            approval_request=None,
            allowed_to_proceed=guard_decision.allowed,
        )
