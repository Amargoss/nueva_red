# AVI v2 Target Architecture

## Vision
AVI v2 is a distributed assistant platform composed of:

- a stable enterprise modular core
- a decoupled edge subsystem
- discoverable nodes over local network
- audio, sensors, and speaker peripherals
- future hardware nodes such as ESP32-based devices

---

## High-Level Architecture

```text
User / Environment
    ↓
Edge Nodes
(audio / speaker / sensor / camera)
    ↓
Discovery + Messaging Layer
(mDNS + MQTT + streaming transport)
    ↓
AVI Core
(orchestrator / memory / skills / policies)
    ↓
Response + Actions
(audio / device control / APIs / files)
