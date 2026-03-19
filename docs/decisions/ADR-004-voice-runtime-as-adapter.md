# ADR-004 — Voice Runtime as Adapter, Not Core

## Status
Accepted

## Context

The notebook voice runtime became highly visible during development:
- microphone capture
- STT
- TTS
- voice loop
- notebook interaction

This visibility risked turning the voice layer into the implicit center of the whole project.

## Decision

Voice is officially an adapter layer.

This includes:
- `assistant/runtime/*`
- `run_avi_voice.py`
- microphone capture
- audio playback
- voice interaction loops

These are valuable, but they are not the architectural center.

## Consequences

### Positive
- the system remains API-first
- core reasoning remains interface-agnostic
- future text, web and mobile clients can reuse the same core

### Negative
- voice-specific code must stop accumulating central business logic

## Rule
No core policy, authorization, planning or orchestration logic may live permanently inside the voice runtime.
