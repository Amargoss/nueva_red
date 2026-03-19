from __future__ import annotations

from dataclasses import dataclass, field
from time import time
from typing import Any

from assistant.distributed.node_capability_map import NodeCapabilityMap
from assistant.skills.marketplace.candidate_models import SkillCandidate, SkillVersion


@dataclass(slots=True)
class RolloutAssignment:
    node_id: str
    candidate_id: str
    target_version: str
    status: str = "assigned"
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class RolloutPlan:
    rollout_id: str
    candidate_id: str
    target_version: str
    assignments: list[RolloutAssignment]
    rollout_scope: str
    created_at: float = field(default_factory=time)


class DistributedSkillRollout:
    """
    Creates distributed rollout plans for candidate capabilities.
    """

    def __init__(self, capability_map: NodeCapabilityMap) -> None:
        self.capability_map = capability_map

    def create_plan(
        self,
        *,
        candidate: SkillCandidate,
        version: SkillVersion,
        target_node_ids: list[str],
        rollout_scope: str = "canary",
    ) -> RolloutPlan:
        assignments: list[RolloutAssignment] = []

        for node_id in target_node_ids:
            assignments.append(
                RolloutAssignment(
                    node_id=node_id,
                    candidate_id=candidate.candidate_id,
                    target_version=f"v{version.version_number}",
                    metadata={
                        "candidate_name": candidate.name,
                        "scope": rollout_scope,
                    },
                )
            )

        return RolloutPlan(
            rollout_id=f"rollout-{candidate.candidate_id}-v{version.version_number}",
            candidate_id=candidate.candidate_id,
            target_version=f"v{version.version_number}",
            assignments=assignments,
            rollout_scope=rollout_scope,
        )

    def apply_plan(self, plan: RolloutPlan) -> int:
        applied = 0
        for assignment in plan.assignments:
            updated = self.capability_map.set_capability_version(
                node_id=assignment.node_id,
                capability_name=assignment.candidate_id,
                version=assignment.target_version,
            )
            if updated:
                assignment.status = "applied"
                applied += 1
            else:
                assignment.status = "failed"
        return applied
