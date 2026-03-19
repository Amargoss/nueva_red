# AVI Cognitive Refactor Masterplan

## Objetivo
Transformar AVI desde una arquitectura modular fragmentada hacia un Cognitive Kernel central, sin romper el sistema actual.

## Principios
1. No rehacer desde cero.
2. No romper el baseline existente.
3. Introducir primero observación, luego control.
4. Toda evolución futura debe ser reversible.
5. El pipeline debe adelgazar; no crecer.
6. El supervisor debe convertirse en scheduler ejecutivo, no en módulo gigante.
7. Skills, tools, memory y world model deben quedar desacoplados del pipeline.

## Estado actual resumido
AVI contiene tres líneas cognitivas parciales:
1. Ruta legacy principal:
   - runtime -> core/pipeline_service -> intent/planner -> action_service
2. Ruta supervisor:
   - supervisor -> execution_context -> policy -> tools/memory/response
3. Ruta orchestrator paralela:
   - orchestrator/graph -> executor/simulation/economy/...

## Objetivo arquitectónico final
Interfaces / Adapters
↓
Pipeline
↓
Cognitive Kernel
↓
Supervisor
↓
Planning / Agents / Skills / Tools / Memory / Learning / World Model / Curiosity / Genome
↓
Distributed Layer

## Fases oficiales
- Fase 0: congelación y baseline
- Fase 1: shadow orchestration + telemetría cognitiva
- Fase 2: curiosidad mínima y experimentación
- Fase 3: consolidación del aprendizaje
- Fase 4: kernel ejecutivo real
- Fase 5: task genome y heurísticas
- Fase 6: evolución de skills
- Fase 7: teoría y meta-heurísticas
- Fase 8: evolución distribuida
- Fase 9: gobierno evolutivo fuerte
- Fase 10: endurecimiento y autonomía sostenida
