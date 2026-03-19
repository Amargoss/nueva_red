from pathlib import Path

from assistant.distributed.persistent_federated_skill_registry import PersistentFederatedSkillRegistry
from assistant.distributed.persistent_node_capability_map import PersistentNodeCapabilityMap
from assistant.persistence.sqlite_store import SQLiteStore


def test_persistent_distributed_stores_roundtrip(tmp_path: Path):
    capability_store = SQLiteStore(tmp_path / "avi.db", "capability_map")
    registry_store = SQLiteStore(tmp_path / "avi.db", "federated_registry")

    capability_map = PersistentNodeCapabilityMap(capability_store)
    registry = PersistentFederatedSkillRegistry(registry_store)

    capability_map.upsert(node_id="node-1", capabilities={"cand-1": "v1"})
    registry.upsert(
        candidate_id="cand-1",
        version="v1",
        nodes=["node-1"],
        state="experimental",
    )

    assert capability_map.get("node-1") is not None
    assert registry.get("cand-1", "v1") is not None
