from __future__ import annotations

from dataclasses import dataclass, field

from assistant.distributed.federated_skill_registry import FederatedSkillRegistry
from assistant.distributed.node_capability_map import NodeCapabilityMap


@dataclass(slots=True)
class ReconciliationIssue:
    node_id: str
    candidate_id: str
    runtime_version: str | None
    federated_versions: list[str] = field(default_factory=list)
    message: str = ""


@dataclass(slots=True)
class ReconciliationResult:
    consistent: bool
    issues: list[ReconciliationIssue]


class StateReconciler:
    """
    Reconciles node runtime state against federated registry state.
    """

    def reconcile(
        self,
        *,
        capability_map: NodeCapabilityMap,
        federated_registry: FederatedSkillRegistry,
    ) -> ReconciliationResult:
        issues: list[ReconciliationIssue] = []

        snapshots = capability_map.all()
        records = federated_registry.all()

        for snapshot in snapshots:
            for candidate_id, runtime_version in snapshot.capabilities.items():
                matching_versions = [
                    record.version
                    for record in records
                    if record.candidate_id == candidate_id and snapshot.node_id in record.nodes
                ]

                if not matching_versions:
                    issues.append(
                        ReconciliationIssue(
                            node_id=snapshot.node_id,
                            candidate_id=candidate_id,
                            runtime_version=runtime_version,
                            federated_versions=[],
                            message="Capability presente en runtime pero ausente en registro federado.",
                        )
                    )
                    continue

                if runtime_version not in matching_versions:
                    issues.append(
                        ReconciliationIssue(
                            node_id=snapshot.node_id,
                            candidate_id=candidate_id,
                            runtime_version=runtime_version,
                            federated_versions=matching_versions,
                            message="Versión runtime no coincide con estado federado.",
                        )
                    )

        return ReconciliationResult(
            consistent=len(issues) == 0,
            issues=issues,
        )
