from __future__ import annotations

from dataclasses import dataclass

from assistant.distributed.collective_evaluator import (
    CollectiveEvaluation,
    CollectiveEvaluator,
    NodeEvaluation,
)
from assistant.distributed.distributed_rollback import (
    DistributedRollbackManager,
    DistributedRollbackResult,
)
from assistant.distributed.federated_skill_registry import FederatedSkillRegistry
from assistant.distributed.node_capability_map import NodeCapabilityMap
from assistant.distributed.skill_rollout import DistributedSkillRollout, RolloutPlan
from assistant.skills.marketplace.candidate_models import SkillCandidate, SkillVersion


@dataclass(slots=True)
class DistributedEvolutionResult:
    rollout_plan: RolloutPlan
    collective_evaluation: CollectiveEvaluation
    rollback_result: DistributedRollbackResult | None


class DistributedEvolutionManager:
    """
    Orchestrates distributed rollout, collective evaluation, federated registration,
    and rollback when needed.
    """

    def __init__(
        self,
        *,
        capability_map: NodeCapabilityMap | None = None,
        federated_registry: FederatedSkillRegistry | None = None,
        collective_evaluator: CollectiveEvaluator | None = None,
    ) -> None:
        self.capability_map = capability_map or NodeCapabilityMap()
        self.federated_registry = federated_registry or FederatedSkillRegistry()
        self.collective_evaluator = collective_evaluator or CollectiveEvaluator()
        self.rollout = DistributedSkillRollout(self.capability_map)
        self.rollback_manager = DistributedRollbackManager(self.capability_map)

    def evolve_distributed(
        self,
        *,
        candidate: SkillCandidate,
        version: SkillVersion,
        target_node_ids: list[str],
        node_evaluations: list[NodeEvaluation],
    ) -> DistributedEvolutionResult:
        plan = self.rollout.create_plan(
            candidate=candidate,
            version=version,
            target_node_ids=target_node_ids,
            rollout_scope="canary",
        )
        self.rollout.apply_plan(plan)

        self.federated_registry.upsert(
            candidate_id=candidate.candidate_id,
            version=f"v{version.version_number}",
            nodes=target_node_ids,
            state="experimental",
            metadata={"candidate_name": candidate.name},
        )

        collective = self.collective_evaluator.evaluate(
            candidate_id=candidate.candidate_id,
            node_evaluations=node_evaluations,
        )

        rollback_result = None
        if collective.verdict == "rollback":
            rollback_result = self.rollback_manager.rollback(
                candidate_id=candidate.candidate_id,
                target_node_ids=target_node_ids,
                rollback_version="v0",
            )
            self.federated_registry.upsert(
                candidate_id=candidate.candidate_id,
                version=f"v{version.version_number}",
                nodes=target_node_ids,
                state="rolled_back",
                metadata={"reason": "collective_verdict_rollback"},
            )
        elif collective.verdict == "promote":
            self.federated_registry.upsert(
                candidate_id=candidate.candidate_id,
                version=f"v{version.version_number}",
                nodes=target_node_ids,
                state="validated_distributed",
                metadata={"reason": "collective_verdict_promote"},
            )

        return DistributedEvolutionResult(
            rollout_plan=plan,
            collective_evaluation=collective,
            rollback_result=rollback_result,
        )
