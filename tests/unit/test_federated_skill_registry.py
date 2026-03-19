from assistant.distributed.federated_skill_registry import FederatedSkillRegistry


def test_federated_skill_registry_upserts_records():
    registry = FederatedSkillRegistry()

    registry.upsert(
        candidate_id="cand-1",
        version="v1",
        nodes=["node-2", "node-1"],
        state="experimental",
    )

    record = registry.get("cand-1", "v1")
    assert record is not None
    assert record.nodes == ["node-1", "node-2"]
    assert record.state == "experimental"
