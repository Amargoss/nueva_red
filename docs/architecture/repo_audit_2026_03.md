# AVI Repository Audit — March 2026

## Purpose

This audit establishes the current structural state of the AVI repository before introducing the new executive multi-agent supervisor.

The goal is to avoid:
- duplicated centers of control
- architectural drift
- accidental coupling between core logic and interfaces
- parallel orchestration systems
- future rewrites caused by poor boundaries

---

## Current repository reality

The repository currently contains at least four overlapping architectural directions:

1. Distributed / edge AVI
2. Notebook conversational runtime
3. Early cognitive core
4. Broad assistant platform ambitions

These directions are not invalid, but they currently coexist without a single enforced executive center.

That is the main architectural risk.

---

## Main problem detected

The project currently has multiple competing “centers”:

- `assistant/core/pipeline_service.py`
- `assistant/orchestrator/*`
- `assistant/interface/*`
- `assistant/runtime/*`
- `assistant/agents/*`

This must be corrected before new core logic is added.

---

## Architectural decision from this audit

From this point forward:

- voice is an adapter
- CLI is an adapter
- HTTP/API is an adapter
- notebook runtime is an adapter
- the future center is the executive supervisor core

The system will be rebuilt around:

- supervisor
- orchestration
- authorization
- agents
- tools
- memory
- response
- skill builder
- API-first core

---

## Keep / Freeze / Refactor / Deprecate classification

### KEEP

These modules remain valid and useful:

- `assistant/perception/*`
- `assistant/planning/*`
- `assistant/reflection/*`
- `assistant/memory/*`
- `assistant/skills/*`
- `assistant/security/*`
- `assistant/governance/*`
- `assistant/executor/*`
- `assistant/config/*`
- `assistant/audio/stt/*`
- `assistant/audio/tts/*`
- `assistant/audio/providers.py`
- `assistant/ai/providers.py`

### FREEZE

These modules are preserved but paused:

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
- `tools/simulators/*`

### REFACTOR

These modules remain useful but must be reinterpreted as adapter or legacy transitional layers:

- `assistant/runtime/*`
- `assistant/audio/microphone_stream.py`
- `assistant/audio/audio_io.py`
- `assistant/audio/gateway.py`
- `assistant/interface/*`
- `assistant/adapters/*`
- `run_avi_voice.py`
- `assistant/agents/*`

### DEPRECATE AS CENTRAL AUTHORITY

These modules must no longer act as the main architectural center:

- `assistant/core/pipeline_service.py`
- `assistant/orchestrator/*`
- `assistant/main.py`
- `main.py`

---

## Immediate rule after this audit

No new architectural center may be introduced outside the future official core:

- `assistant/supervisor/`
- `assistant/orchestration/`
- `assistant/authorization/`
- `assistant/tools/`
- `assistant/response/`
- `assistant/api/`

---

## Why this matters

Without this correction, AVI would continue evolving as a mixture of:
- notebook assistant
- home automation runtime
- distributed edge platform
- prompt-routed orchestrator
- API platform

That would eventually force a rewrite.

This audit prevents that.
