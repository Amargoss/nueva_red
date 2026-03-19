from pathlib import Path
from time import time

from assistant.distributed.node_health import NodeHealth
from assistant.runtime.runtime_stack import build_runtime_stack


class MockKernel:
    def process_text(self, *, text, target_device_id=None):
        return {
            "text": text,
            "intent": "conversation",
            "response_text": "ok",
            "source_mode": "planned",
        }


def test_runtime_stack_persistent_node_health_cycle(tmp_path: Path):
    stack = build_runtime_stack(
        cognitive_kernel=MockKernel(),
        persistent=True,
        base_dir=tmp_path,
    )

    assert stack.heartbeat_monitor is not None
    assert stack.node_health_checker is not None

    stack.heartbeat_monitor.ingest(
        node_id="node-1",
        payload={"cpu": 0.3, "memory_pressure": 0.4, "online": True},
    )

    heartbeat = stack.heartbeat_monitor.latest("node-1")
    assert heartbeat is not None

    ok, message = stack.node_health_checker.evaluate(
        NodeHealth(
            node_id="node-1",
            heartbeat_age_seconds=max(0.0, time() - heartbeat.received_at),
            cpu_load=heartbeat.payload["cpu"],
            memory_pressure=heartbeat.payload["memory_pressure"],
            online=heartbeat.payload["online"],
        )
    )

    assert ok is True
    assert "saludable" in message.lower()
