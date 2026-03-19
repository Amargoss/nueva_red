from __future__ import annotations

from dataclasses import dataclass

from assistant.distributed.federated_skill_registry import FederatedSkillRegistry
from assistant.distributed.node_capability_map import NodeCapabilityMap


@dataclass(slots=True)
class DistributedOpsComponents:
    capability_map: NodeCapabilityMap
    federated_registry: FederatedSkillRegistry


def build_distributed_ops_components() -> DistributedOpsComponents:
    return DistributedOpsComponents(
        capability_map=NodeCapabilityMap(),
        federated_registry=FederatedSkillRegistry(),
    )
