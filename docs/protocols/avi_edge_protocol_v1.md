
---

# 6) `docs/protocols/avi_edge_protocol_v1.md`

```md
# AVI Edge Protocol v1

## Purpose
This document defines the initial control-plane protocol for AVI edge nodes.

---

## Protocol Version
`1.0`

---

## Node Types
- `audio_input`
- `speaker`
- `sensor`
- `camera`
- `hybrid`

---

## Transport Types
- `mqtt`
- `websocket`
- `http_stream`
- `local_simulation`

---

## Capability Types
- `mic`
- `speaker`
- `wake_word`
- `motion`
- `presence`
- `temperature`
- `humidity`
- `camera`
- `light_control`
- `relay_control`

---

## Registration Payload

```json
{
  "protocol_version": "1.0",
  "node_id": "kitchen-mic-01",
  "node_type": "audio_input",
  "transport": "mqtt",
  "capabilities": ["mic", "wake_word"],
  "room": "kitchen",
  "status": "online",
  "host": "192.168.1.50",
  "port": 1883,
  "metadata": {
    "vendor": "esp32",
    "model": "s3"
  },
  "timestamp": "2026-03-11T20:00:00Z"
}
## Heartbeat Payload
{
  "protocol_version": "1.0",
  "node_id": "kitchen-mic-01",
  "status": "online",
  "timestamp": "2026-03-11T20:00:10Z",
  "metrics": {
    "uptime_seconds": 120,
    "wifi_rssi": -62,
    "free_heap": 132000
  }
}
## Status Change Payload
{
  "protocol_version": "1.0",
  "node_id": "kitchen-mic-01",
  "status": "degraded",
  "timestamp": "2026-03-11T20:00:20Z",
  "reason": "audio_buffer_overrun"
}
## Audio Control Envelope
{
  "protocol_version": "1.0",
  "correlation_id": "0e61f3f4-8e70-4c5a-bdb2-2091de734111",
  "session_id": "audio-session-001",
  "node_id": "kitchen-mic-01",
  "sequence": 1,
  "codec": "pcm16",
  "sample_rate_hz": 16000,
  "channels": 1,
  "timestamp": "2026-03-11T20:00:30Z"
}
## Speaker Playback Command
{
  "protocol_version": "1.0",
  "correlation_id": "7dd1f110-f1db-4f95-b281-c43e55777ee1",
  "target_node_id": "kitchen-speaker-01",
  "command": "play_audio",
  "format": "wav",
  "session_id": "audio-session-001",
  "timestamp": "2026-03-11T20:00:45Z"
}
