from assistant.distributed.auto_repair_reconciler import AutoRepairReconciler
from assistant.distributed.federated_skill_registry import FederatedSkillRegistry
from assistant.distributed.node_capability_map import NodeCapabilityMap


def test_auto_repair_reconciler_fixes_version_mismatch():
    capability_map = NodeCapabilityMap()
    registry = FederatedSkillRegistry()

    capability_map.upsert(node_id="node-1", capabilities={"cand-1": "v2"})
    registry.upsert(
        candidate_id="cand-1",
        version="v1",
        nodes=["node-1"],
        state="stable",
    )

    repairer = AutoRepairReconciler()
    result = repairer.repair(
        capability_map=capability_map,
        federated_registry=registry,
    )

    assert result.repaired_count == 1
    assert capability_map.get("node-1").capabilities["cand-1"] == "v1"
