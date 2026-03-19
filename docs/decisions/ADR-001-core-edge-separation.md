
---

# 3) `docs/decisions/ADR-001-core-edge-separation.md`

```md
# ADR-001: Core / Edge Separation

## Status
Accepted

## Context
`new_avi` already contains a significant enterprise modular assistant core. AVI v2 introduces distributed peripherals and home intelligence behaviors that should not destabilize the existing core.

## Decision
The architecture is split into:

- AVI Core
- AVI Edge

### AVI Core
Contains:
- orchestration
- planning
- reflection
- memory
- skills
- executor
- security
- governance
- API / CLI / desktop

### AVI Edge
Contains:
- node protocol
- node registration
- discovery
- MQTT bus
- audio gateway
- STT/TTS provider abstraction
- hardware nodes
- ESP32 firmware
- sensor routing
- speaker routing

## Consequences

### Positive
- preserves current codebase stability
- enables incremental evolution
- allows simulation before hardware
- keeps Linux and Windows compatibility manageable

### Negative
- introduces additional abstraction layers
- requires adapters between edge and current orchestrator

## Rejected Alternatives
- full rewrite of `new_avi`
- direct coupling of ESP32 code into the core
- single-process monolithic design
