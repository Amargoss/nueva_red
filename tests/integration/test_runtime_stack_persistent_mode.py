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


def test_runtime_stack_builds_in_persistent_mode(tmp_path: Path):
    stack = build_runtime_stack(
        cognitive_kernel=MockKernel(),
        persistent=True,
        base_dir=tmp_path,
    )

    assert stack.persistent is True
    assert stack.capability_map is not None
    assert stack.federated_registry is not None

    stack.capability_map.upsert(
        node_id="node-1",
        capabilities={"cand-1": "v1"},
    )
    snapshot = stack.capability_map.get("node-1")

    assert snapshot is not None
    assert snapshot.capabilities["cand-1"] == "v1"
