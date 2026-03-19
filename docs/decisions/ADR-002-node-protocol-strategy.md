# ADR-002: Node Protocol Strategy

## Status
Accepted

## Context
AVI v2 requires multiple node types to register and communicate with the core without hard-coding a specific hardware implementation.

## Decision
Use a layered node communication strategy:

- mDNS for local discovery
- MQTT for registration, heartbeat, and events
- streaming transport for audio payloads

## Protocol Choices

### Discovery
mDNS service type:
- `_avi-node._tcp.local.`

### Event Bus
MQTT topic families:
- `avi/nodes/register`
- `avi/nodes/heartbeat`
- `avi/nodes/status`
- `avi/audio/input`
- `avi/audio/control`
- `avi/speaker/play`
- `avi/sensors/events`
- `avi/system/broadcast`

### Payloads
Payloads will be JSON for control-plane messages.

### Versioning
All payloads must include:
- `protocol_version`
- `node_id`
- `timestamp`
- `correlation_id` when applicable

## Consequences

### Positive
- flexible for ESP32, Python simulators, Raspberry Pi, or other nodes
- keeps node lifecycle observable
- works well on local networks

### Negative
- additional operational complexity
- requires MQTT broker in distributed mode

## Rejected Alternatives
- raw TCP-only design
- HTTP polling for node discovery
- MQTT-only audio streaming for long-form audio
