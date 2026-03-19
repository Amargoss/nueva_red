from __future__ import annotations

from dataclasses import dataclass

from assistant.distributed.state_reconciler import StateReconciler


@dataclass(slots=True)
class AutoRepairResult:
    repaired_count: int
    remaining_issues: int
    success: bool


class AutoRepairReconciler:
    """
    Repairs runtime capability versions by aligning them with federated state.
    """

    def __init__(self, reconciler: StateReconciler | None = None) -> None:
        self.reconciler = reconciler or StateReconciler()

    def repair(
        self,
        *,
        capability_map,
        federated_registry,
    ) -> AutoRepairResult:
        initial = self.reconciler.reconcile(
            capability_map=capability_map,
            federated_registry=federated_registry,
        )

        repaired = 0
        for issue in initial.issues:
            if issue.federated_versions:
                capability_map.set_capability_version(
                    node_id=issue.node_id,
                    capability_name=issue.candidate_id,
                    version=issue.federated_versions[-1],
                )
                repaired += 1

        final = self.reconciler.reconcile(
            capability_map=capability_map,
            federated_registry=federated_registry,
        )

        return AutoRepairResult(
            repaired_count=repaired,
            remaining_issues=len(final.issues),
            success=len(final.issues) == 0,
        )
