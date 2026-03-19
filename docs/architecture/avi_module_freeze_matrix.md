# AVI Module Freeze Matrix

## Conservar
- assistant/runtime
- assistant/audio
- assistant/skills
- assistant/tools
- assistant/memory
- assistant/security
- assistant/executor
- assistant/config
- assistant/telemetry
- assistant/nodes
- assistant/discovery
- assistant/integration

## Conservar y refactorizar
- assistant/core
- assistant/supervisor
- assistant/planning
- assistant/agents
- assistant/learning
- assistant/world_model
- assistant/interface

## Fusionar
- assistant/training -> assistant/learning
- assistant/supervisor/planner.py -> assistant/planning/planner.py
- assistant/simulation -> conceptualmente hacia world_model/learning

## Congelar
- assistant/home
- assistant/orchestrator
- assistant/marketplace
- assistant/economy
- assistant/scalability

## Crear
- assistant/cognitive_kernel
- assistant/curiosity
- assistant/genome

## No tocar profundamente al inicio
- assistant/runtime/conversation_runtime.py
- assistant/audio/*
- assistant/home/*
- assistant/nodes/*
- assistant/discovery/*
