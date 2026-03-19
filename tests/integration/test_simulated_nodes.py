from assistant.discovery.node_registry import NodeRegistry
from assistant.discovery.heartbeat_monitor import HeartbeatMonitor
from assistant.discovery.service_registry import ServiceRegistry
from assistant.discovery.mdns_discovery import MdnsDiscovery
from assistant.integration.mqtt_bus import MqttBus
from assistant.nodes.simulated.audio_node import SimulatedAudioNode


def test_simulated_node_registers():

    registry = NodeRegistry()
    bus = MqttBus()
    mdns = MdnsDiscovery()
    monitor = HeartbeatMonitor(registry)

    service = ServiceRegistry(registry, bus, mdns, monitor)

    service.start()

    node = SimulatedAudioNode("sim-test", bus)

    node.register()
    node.send_heartbeat()

    assert registry.count() == 1
    assert registry.get("sim-test") is not None
