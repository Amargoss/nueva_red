# ADR-005 — Freeze Non-Core Domains

## Status
Accepted

## Context

The repository already contains valid but non-priority domains:
- home automation
- distributed nodes
- discovery protocols
- world model
- simulation
- marketplace
- economy
- training
- scalability

Continuing to evolve all of them simultaneously would fragment the architecture.

## Decision

The following domains are frozen until the executive core is complete:

- `assistant/home/*`
- `assistant/discovery/*`
- `assistant/nodes/*`
- `assistant/integration/*`
- `assistant/world_model/*`
- `assistant/simulation/*`
- `assistant/marketplace/*`
- `assistant/economy/*`
- `assistant/training/*`
- `assistant/scalability/*`

## Consequences

### Positive
- focus remains on the real core
- less architectural drift
- fewer moving parts during supervisor implementation

### Negative
- some previously active branches lose short-term priority

## Rule
Frozen domains may be maintained for breakage, but no new architecture should be built on top of them until the executive multi-agent core is stable.
