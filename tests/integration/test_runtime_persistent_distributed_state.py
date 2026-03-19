from pathlib import Path

from assistant.distributed.persistent_federated_skill_registry import PersistentFederatedSkillRegistry
from assistant.distributed.persistent_node_capability_map import PersistentNodeCapabilityMap
from assistant.persistence.sqlite_store import SQLiteStore


def test_runtime_persistent_distributed_state_roundtrip(tmp_path: Path):
    db_path = tmp_path / "avi_runtime.db"

    capability_store = SQLiteStore(db_path, "capability_map")
    registry_store = SQLiteStore(db_path, "federated_registry")

    capability_map = PersistentNodeCapabilityMap(capability_store)
    federated_registry = PersistentFederatedSkillRegistry(registry_store)

    capability_map.upsert(
        node_id="node-1",
        capabilities={"cand-1": "v1"},
        status="online",
    )

    federated_registry.upsert(
        candidate_id="cand-1",
        version="v1",
        nodes=["node-1"],
        state="validated_distributed",
    )

    snapshot = capability_map.get("node-1")
    record = federated_registry.get("cand-1", "v1")

    assert snapshot is not None
    assert record is not None
    assert snapshot.capabilities["cand-1"] == "v1"
    assert record.state == "validated_distributed"
