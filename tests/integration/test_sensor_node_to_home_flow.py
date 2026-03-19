from assistant.discovery.heartbeat_monitor import HeartbeatMonitor
from assistant.discovery.mdns_discovery import MdnsDiscovery
from assistant.discovery.node_registry import NodeRegistry
from assistant.discovery.service_registry import ServiceRegistry
from assistant.home.context_manager import HomeContextManager
from assistant.home.event_router import HomeEventRouter
from assistant.home.mqtt_home_bridge import MqttHomeBridge
from assistant.home.world_model_bridge import HomeWorldModelBridge
from assistant.integration.mqtt_bus import MqttBus
from assistant.nodes.simulated.sensor_node import SimulatedSensorNode


def test_simulated_sensor_node_updates_home_and_world_model() -> None:
    registry = NodeRegistry()
    bus = MqttBus()
    mdns = MdnsDiscovery()
    monitor = HeartbeatMonitor(registry)

    service_registry = ServiceRegistry(registry, bus, mdns, monitor)
    service_registry.start()

    context_manager = HomeContextManager()
    event_router = HomeEventRouter(context_manager)
    home_bridge = MqttHomeBridge(bus, event_router)
    home_bridge.start()

    sensor = SimulatedSensorNode("sensor-kitchen-01", bus, room_id="kitchen")
    sensor.register()
    sensor.heartbeat()

    bus.publish(
        "avi/sensors/events",
        {
            "node_id": "sensor-kitchen-01",
            "room_id": "kitchen",
            "sensor_type": "motion",
            "event": "motion",
            "value": True,
        },
    )

    store = {}
    world_bridge = HomeWorldModelBridge(context_manager, store)
    result = world_bridge.sync()

    assert registry.get("sensor-kitchen-01") is not None
    assert context_manager.get_room("kitchen") is not None
    assert result["home"]["rooms"]["kitchen"]["occupied"] is True
