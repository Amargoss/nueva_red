from pathlib import Path

from assistant.runtime.runtime_stack import build_runtime_stack


class MockKernel:
    def process_text(self, *, text, target_device_id=None):
        return {
            "text": text,
            "intent": "conversation",
            "response_text": "ok",
            "source_mode": "planned",
        }


def test_runtime_stack_persistent_reconciliation_and_snapshot_cycle(tmp_path: Path):
    stack = build_runtime_stack(
        cognitive_kernel=MockKernel(),
        persistent=True,
        base_dir=tmp_path,
    )

    assert stack.reconciler is not None
    assert stack.auto_repair is not None
    assert stack.snapshot_manager is not None

    stack.capability_map.upsert(
        node_id="node-1",
        capabilities={"cand-1": "v2"},
    )
    stack.federated_registry.upsert(
        candidate_id="cand-1",
        version="v1",
        nodes=["node-1"],
        state="stable",
    )

    repair = stack.auto_repair.repair(
        capability_map=stack.capability_map,
        federated_registry=stack.federated_registry,
    )

    snapshot = stack.snapshot_manager.create_snapshot(
        snapshot_id="snap-1",
        operations_summary={"repairs": repair.repaired_count},
        active_nodes=["node-1"],
    )

    assert repair.repaired_count == 1
    assert snapshot.snapshot_id == "snap-1"
    assert stack.capability_map.get("node-1").capabilities["cand-1"] == "v1"
