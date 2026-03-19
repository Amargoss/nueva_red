from assistant.distributed.federated_skill_registry import FederatedSkillRegistry
from assistant.distributed.node_capability_map import NodeCapabilityMap
from assistant.distributed.state_reconciler import StateReconciler


def test_state_reconciler_detects_version_mismatch():
    capability_map = NodeCapabilityMap()
    registry = FederatedSkillRegistry()

    capability_map.upsert(node_id="node-1", capabilities={"cand-1": "v2"})
    registry.upsert(
        candidate_id="cand-1",
        version="v1",
        nodes=["node-1"],
        state="experimental",
    )

    reconciler = StateReconciler()
    result = reconciler.reconcile(
        capability_map=capability_map,
        federated_registry=registry,
    )

    assert result.consistent is False
    assert len(result.issues) == 1
