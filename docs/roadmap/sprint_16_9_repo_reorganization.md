# Sprint 16.9 — Repository Reorganization Sprint

## Objective

Prepare the AVI repository for the future executive supervisor by:
- auditing the repository
- classifying all domains
- freezing non-core areas
- declaring the official target architecture
- preventing new drift

## Deliverables

- repository audit document
- target module map
- executive core ADR
- voice adapter ADR
- frozen domains ADR

## Repository classification summary

### Keep
- perception
- planning
- reflection
- memory
- skills
- security
- governance
- executor
- config
- audio STT/TTS providers

### Freeze
- home
- discovery
- nodes
- integration
- world_model
- simulation
- marketplace
- economy
- training
- scalability

### Refactor
- runtime
- interface
- audio runtime files
- adapters
- current agents

### Deprecate as center
- core pipeline service
- legacy orchestrator
- duplicate main entrypoints

## Immediate next step after this sprint

Implement the new executive supervisor core under:

- `assistant/supervisor/`
- `assistant/orchestration/`
- `assistant/authorization/`

No new central logic should be added anywhere else.

## Acceptance criteria

This sprint is complete when:
- the architecture is documented
- the current repository is classified
- frozen domains are explicitly declared
- the future center is unambiguous
- the team can begin Supervisor implementation without structural confusion
