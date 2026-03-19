from assistant.distributed.distributed_rollback import DistributedRollbackManager
from assistant.distributed.node_capability_map import NodeCapabilityMap


def test_distributed_rollback_updates_nodes():
    capability_map = NodeCapabilityMap()
    capability_map.upsert(node_id="node-1", capabilities={"cand-1": "v2"})
    capability_map.upsert(node_id="node-2", capabilities={"cand-1": "v2"})

    manager = DistributedRollbackManager(capability_map)
    result = manager.rollback(
        candidate_id="cand-1",
        target_node_ids=["node-1", "node-2"],
        rollback_version="v1",
    )

    assert result.success is True
    assert capability_map.get("node-1").capabilities["cand-1"] == "v1"
    assert capability_map.get("node-2").capabilities["cand-1"] == "v1"
