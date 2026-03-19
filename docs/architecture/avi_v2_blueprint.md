# AVI v2 Blueprint

## Purpose
This blueprint defines the initial architecture for AVI v2, extending the existing `new_avi` enterprise modular core into a distributed home assistant platform.

---

## Architecture Overview

```text
                AVI CORE
 ------------------------------------------------
 | Orchestrator | Skills | Memory | Policies    |
 | Executor     | API    | CLI    | Telemetry   |
 ------------------------------------------------
                    ↑
                    |
          Edge Adapters / Contracts
                    |
 ------------------------------------------------
 | Discovery | Registry | MQTT Bus | Audio GW   |
 ------------------------------------------------
        ↑             ↑              ↑
        |             |              |
 ------------------------------------------------
 | Audio Nodes | Speaker Nodes | Sensor Nodes   |
 ------------------------------------------------
