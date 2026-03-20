# ADR-006 — Supervisor Executive Core Ownership

## Estado

Aceptada.

## Fecha

2026-03-20.

## Contexto

AVI acumuló responsabilidad ejecutiva en varios puntos del sistema, incluyendo rutas legacy y adapters. Eso produce dispersión, ambigüedad de ownership y riesgo de seguir agregando lógica central fuera del núcleo correcto.

Sprint 0 exige congelar arquitectura y contratos para evitar que el sistema siga creciendo de forma improvisada.

## Decisión

A partir de esta ADR:

1. El `Supervisor` pasa a ser el sistema operativo ejecutivo oficial de AVI.
2. `assistant/orchestration/` pasa a ser el hogar del `ExecutionContext` y los tipos canónicos del ciclo ejecutivo.
3. Los adapters sólo pueden traducir/transmitir/renderizar; no pueden recibir lógica ejecutiva central nueva.
4. `assistant/core/pipeline_service.py` queda congelado conceptualmente como ruta legacy a descomponer, no como dueño de nueva lógica central.
5. Toda acción sensible debe pasar por autorización explícita, auditoría y policy.
6. `assistant/cognitive_kernel/` queda declarado como capa subordinada de ejecución/scheduling bajo `SupervisorKernel`, no como segundo centro ejecutivo.
7. Todo PR futuro debe declarar ownership, contratos, validación y rollback.

## Consecuencias

### Positivas

- ownership más claro por carpeta;
- decisiones ejecutivas centralizadas en un único centro;
- mejor trazabilidad de cambios;
- menor riesgo de reintroducir un segundo cerebro ejecutivo o meter lógica sensible en adapters.

### Costes

- habrá que migrar responsabilidades legacy gradualmente;
- algunos módulos actuales quedarán temporalmente duplicados o en transición;
- `CognitiveKernel` deberá perder cualquier semántica ambigua de autoridad final;
- futuras implementaciones deberán respetar esta frontera aunque sea más lento al principio.

## Referencias

- `docs/architecture/supervisor-executive-core.md`
- `docs/protocols/execution-context-contract.md`
- `docs/protocols/authorization-decision-contract.md`
- `docs/protocols/tool-contract.md`
- `docs/protocols/memory-policy-contract.md`
- `docs/roadmap/avi-master-roadmap-2026-03-20.md`
