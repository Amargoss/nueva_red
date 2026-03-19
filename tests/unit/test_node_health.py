from assistant.distributed.node_health import NodeHealth, NodeHealthChecker


def test_node_health_checker_blocks_unhealthy_node():
    checker = NodeHealthChecker()

    ok, message = checker.evaluate(
        NodeHealth(
            node_id="node-1",
            heartbeat_age_seconds=45,
            cpu_load=0.3,
            memory_pressure=0.4,
            online=True,
        )
    )

    assert ok is False
    assert "Heartbeat" in message
