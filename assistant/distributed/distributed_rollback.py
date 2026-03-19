from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from assistant.distributed.node_capability_map import NodeCapabilityMap


@dataclass(slots=True)
class DistributedRollbackNodeResult:
    node_id: str
    success: bool
    message: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class DistributedRollbackResult:
    candidate_id: str
    rollback_version: str
    node_results: list[DistributedRollbackNodeResult]

    @property
    def success(self) -> bool:
        return all(item.success for item in self.node_results)


class DistributedRollbackManager:
    """
    Rolls back a distributed capability deployment across multiple nodes.
    """

    def __init__(self, capability_map: NodeCapabilityMap) -> None:
        self.capability_map = capability_map

    def rollback(
        self,
        *,
        candidate_id: str,
        target_node_ids: list[str],
        rollback_version: str,
    ) -> DistributedRollbackResult:
        node_results: list[DistributedRollbackNodeResult] = []

        for node_id in target_node_ids:
            updated = self.capability_map.set_capability_version(
                node_id=node_id,
                capability_name=candidate_id,
                version=rollback_version,
            )

            if updated:
                node_results.append(
                    DistributedRollbackNodeResult(
                        node_id=node_id,
                        success=True,
                        message=f"Rollback aplicado a {node_id} -> {rollback_version}",
                    )
                )
            else:
                node_results.append(
                    DistributedRollbackNodeResult(
                        node_id=node_id,
                        success=False,
                        message=f"No se pudo aplicar rollback en {node_id}",
                    )
                )

        return DistributedRollbackResult(
            candidate_id=candidate_id,
            rollback_version=rollback_version,
            node_results=node_results,
        )
