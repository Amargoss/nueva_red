# Current State Map — new_avi Baseline

## Purpose
This document captures the current baseline architecture of `new_avi` before AVI v2 edge/distributed capabilities are added.

The goal is to preserve the stable enterprise modular core while introducing a new decoupled edge subsystem.

---

## Current Core Capabilities

### Orchestration
- Cognitive graph orchestration
- Request interpretation
- Skill routing
- Planning
- Reflection
- Memory update

### Skills
- Skill loader
- Manifest-based skills
- Current known skill families:
  - web_search
  - email
  - pdf_reader

### Memory
- Episodic memory
- Strategic memory
- Vector memory
- Graph memory

### Security / Governance
- Policies
- RBAC / ABAC style controls
- Audit logs
- Sandbox execution
- Secrets handling

### Interfaces
- CLI
- FastAPI API
- Windows desktop shell

### Operations
- Linux install scripts
- Systemd deployment support
- Test suites across multiple layers

---

## Modules To Preserve As Core

The following functional areas are considered stable core and must not be destructively rewritten during AVI v2 implementation:

- `assistant/orchestrator/`
- `assistant/skills/`
- `assistant/memory/`
- `assistant/security/`
- `assistant/governance/`
- `assistant/executor/`
- `assistant/interface/`
- `assistant/telemetry/`
- existing API routes
- existing CLI behavior
- existing tests unless adaptation is strictly required

---

## Gaps Relative To AVI v2

The following capabilities are not yet first-class in the baseline:

- distributed node protocol
- node registry
- mDNS discovery
- MQTT event bus
- edge node lifecycle
- real-time audio gateway
- provider-agnostic STT/TTS interfaces
- ESP32 firmware subsystem
- room-aware output routing
- distributed sensor and speaker nodes
- home automation node/device registry

---

## Integration Strategy

AVI v2 will be introduced as a layered extension:

1. Preserve current enterprise modular core
2. Introduce new edge/distributed subsystems behind interfaces
3. Route new inputs through adapters into the existing core
4. Keep current CLI/API operational throughout transition

---

## Architectural Boundary

### AVI Core
Responsible for:
- cognition
- memory
- policies
- skill execution
- API/CLI/Desktop

### AVI Edge
Responsible for:
- nodes
- discovery
- messaging
- audio ingestion
- physical sensors / speakers / ESP32 hardware

---

## Non-Goals For Sprint 0 / 1
- no destructive refactor of the current orchestrator
- no replacement of existing skills
- no mandatory ESP32 dependency
- no hard coupling to a single STT/TTS vendor
