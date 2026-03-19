from assistant.distributed.mqtt_heartbeat_monitor import MQTTHeartbeatMonitor


def test_mqtt_heartbeat_monitor_tracks_latest_heartbeat():
    monitor = MQTTHeartbeatMonitor()

    monitor.ingest(node_id="node-1", payload={"cpu": 0.4})
    heartbeat = monitor.latest("node-1")

    assert heartbeat is not None
    assert heartbeat.payload["cpu"] == 0.4
