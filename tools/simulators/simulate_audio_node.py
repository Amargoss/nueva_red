from assistant.integration.mqtt_bus import MqttBus
from assistant.nodes.simulated.audio_node import SimulatedAudioNode


def main():

    bus = MqttBus()
    bus.connect()

    node = SimulatedAudioNode("sim-mic-01", bus)

    try:
        node.run()
    except KeyboardInterrupt:
        node.stop()


if __name__ == "__main__":
    main()
