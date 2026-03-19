from assistant.distributed.node_capability_map import NodeCapabilityMap


def test_node_capability_map_tracks_nodes_and_versions():
    capability_map = NodeCapabilityMap()

    capability_map.upsert(
        node_id="node-living",
        capabilities={"cand-1": "v1"},
    )

    snapshot = capability_map.get("node-living")
    assert snapshot is not None
    assert snapshot.capabilities["cand-1"] == "v1"

    updated = capability_map.set_capability_version(
        node_id="node-living",
        capability_name="cand-1",
        version="v2",
    )
    assert updated is True
    assert capability_map.get("node-living").capabilities["cand-1"] == "v2"
