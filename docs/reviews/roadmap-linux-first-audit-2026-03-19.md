# Auditoría real del roadmap Linux-first — 2026-03-19

## Alcance y metodología

Esta auditoría se hizo directamente sobre el árbol de trabajo local del repositorio `Amargoss/nueva_red` en `/workspace/nueva_red`, no sobre una descripción teórica. La revisión combinó:

- recorrido programático del repositorio para medir alcance de revisión;
- lectura de módulos núcleo del runtime, supervisor, planning, distributed, governance, telemetry, memory y despliegue;
- búsqueda de referencias Linux/Windows, trazabilidad, voz, planner, reconciliación, auto-repair, fitness y rollback;
- ejecución de pruebas representativas de control plane, reconciliación y gobernanza evolutiva.

Resultado del barrido programático usado para esta auditoría:

- alcance revisado: **438 archivos**;
- líneas revisadas en alcance textual: **21,704 líneas**;
- exclusiones deliberadas del conteo: `.git/`, `node_modules/` y `.zip`, para evitar inflar la revisión con dependencias vendorizadas o binarios no fuente.

## Veredicto ejecutivo

### Conclusión principal

**El repositorio no cumple todavía el roadmap Linux-first maestro como estado 95%–100% a nivel de sprint completo.**

Hay piezas importantes ya implementadas, especialmente en:

- auditoría y trazabilidad básica;
- control plane y telemetría operativa mínima;
- reconciliación/auto-repair distribuido básico;
- despliegue Linux por `systemd`;
- gobernanza de evolución con policy/authorization/guard;
- heurísticas y genome/planning como base.

Pero el estado real observado sigue siendo el de una base parcial, no el de sprints cerrados al 95%–100%.

### Veredicto Linux-first

**El repositorio tampoco es Linux-first puro en este momento**, porque mantiene una línea explícita de producto para Windows:

- carpeta dedicada `desktop/windows/`; 
- workflow CI `windows-desktop-release.yml` con `runs-on: windows-latest`; 
- documentación principal del proyecto que promociona un “Windows desktop shell”; 
- empaquetado Electron para generar `.exe` y `.msi`.

Si el criterio es “**no debe tener nada para Windows**”, entonces hoy el repositorio **incumple** ese requisito.

## Qué está realmente hecho entre 95% y 100%

> Importante: esta lista aplica a **capacidades concretas**, no a sprints completos.

### 1. Auditoría inmutable básica — ~98%

Estado observado:

- existe logger de auditoría inmutable con hash chaining en `assistant/security/audit.py`;
- el ejecutor registra eventos de ejecución de skills en `audit.log`;
- el `ExecutionContext` del supervisor agrega trazas de auditoría por etapas (`request.normalized`, `mission.classified`, `planner.plan_created`, `reflection.completed`, etc.).

Valoración:

- la capacidad base de dejar rastro existe y está integrada en varios puntos del flujo;
- le faltan aún taxonomías más ricas y cobertura transversal homogénea, pero como capacidad base ya está muy cerca de cerrada.

### 2. Despliegue Linux por systemd — ~97%

Estado observado:

- existe unidad de `systemd` lista para despliegue productivo local en `deploy/systemd/avi08-assistant.service`;
- el README incluye quickstart Linux, `linux_doctor`, y flujo de operación Linux.

Valoración:

- como pieza de operación Linux local, esta parte sí está muy madura;
- faltaría endurecimiento operativo adicional alrededor de herramientas locales y recovery, pero el artefacto de despliegue Linux está prácticamente completo.

### 3. Gobernanza evolutiva básica con policy + authorization + guard — ~95%

Estado observado:

- `EvolutionGovernor` coordina policy, autorización, aprobación y deployment guard;
- `EvolutionPolicy` y `DeploymentGuard` bloquean/condicionan despliegues por fitness y alcance;
- hay pruebas de integración y de control plane cubriendo decisiones de gobernanza.

Valoración:

- el circuito base de autorización/gating sí existe y está bastante completo como base de gobierno;
- lo que falta para Sprint 6 no es esta pieza aislada, sino el pipeline end-to-end completo, sandbox fuerte y reportes automáticos.

### 4. Reconciliación y auto-repair distribuido básico — ~95%

Estado observado:

- `StateReconciler` detecta desalineaciones entre capability map y registro federado;
- `AutoRepairReconciler` corrige mismatches simples de versión;
- `RuntimeStack` integra reconciliación, auto-repair, heartbeat monitor y node health cuando corre en modo persistente;
- existen pruebas unitarias e integración para reconciliación y ciclo de runtime stack.

Valoración:

- la versión básica del mecanismo ya está funcional y probada;
- aún no alcanza el objetivo ambicioso del roadmap en severidad, reintentos, flapping, reparación progresiva y soak testing.

## Evaluación por sprint del roadmap

## Sprint 0 — Disciplina arquitectónica transversal

**Cumplimiento estimado: 30%**

### Evidencia positiva

- sí existe una nueva columna vertebral en `assistant/supervisor/`, `assistant/orchestration/`, `assistant/authorization/`, `assistant/tools/` y `assistant/response`.
- el `ExecutionContext` centraliza auditoría y artefactos del flujo supervisor.

### Lo que falta

- el “centro real” todavía está repartido entre `assistant/runtime/*`, `assistant/core/pipeline_service.py`, `assistant/interface/*`, `assistant/cognitive_kernel/*` y `assistant/supervisor/*`.
- `ConversationRuntime` sigue dependiendo directamente de `PipelineService`, `DialogueManager` y `TurnManager`, con contrato mínimo y sin converger en el centro arquitectónico propuesto.
- `assistant/core/pipeline_service.py` conserva lógica fuerte de orquestación, voz, shadow observation y respuesta.
- no hay checklist de PR ni contrato explícito de ownership por feature dentro del repo.

### Conclusión

La intención arquitectónica correcta existe, pero **la consolidación de ownership todavía está lejos de cerrarse**.

## Sprint 1 — Voice runtime estable

**Cumplimiento estimado: 55%**

### Qué sí está hecho

- existe `ConversationRuntime`;
- existe pipeline STT/TTS desacoplado por providers;
- existe VAD simple (`SimpleVAD`);
- hay tests de VAD, audio gateway y conversación;
- el README documenta backends de voz y modo Linux.

### Qué impide considerarlo 95%–100%

- `ConversationRuntime` no define los estados formales del ciclo de voz del roadmap (`standby`, `activated`, `processing`, `clarification_pending`, etc.);
- ante audio vacío sólo retorna `None`; no hay contrato operativo de recuperación ni eventos de estado;
- no vi métricas explícitas de latencia STT/TTS, ratio de transcript vacío, activación correcta, ignored turn o retries;
- `PipelineService.handle_audio()` no rodea STT/TTS con fallback explícito ni manejo operativo de errores;
- la prueba del runtime de conversación no pudo ejecutarse en este entorno por dependencia ausente de `sounddevice`, lo cual también evidencia fragilidad operacional del stack de voz real.

### Falta concreta

- contrato explícito de estados de voz;
- telemetría STT/TTS y tasas de error;
- recuperación controlada ante fallo de STT/TTS;
- endurecimiento de silencios, transcripts vacíos y timeouts de follow-up.

## Sprint 2 — Conversación + memoria útil

**Cumplimiento estimado: 35%**

### Qué sí está hecho

- existe memoria conversacional corta en `ConversationMemory`;
- `DialogueManager` conserva contexto reciente;
- el flujo supervisor introduce auditoría y plan básico.

### Qué falta de forma importante

- no encontré `RuntimeProfileStore` ni `ProfileMemoryStore` implementados en el árbol revisado;
- no encontré memoria por perfil con promoción, recencia, utilidad o expiración;
- no encontré borrado selectivo gobernado;
- la memoria conversacional es sólo una deque de turnos recientes;
- no encontré el modelo conversacional más avanzado descrito en el roadmap (repair/clarification/shorten/step-by-step con métricas específicas);
- `OperationGuard` todavía deja explícito que el manejo de confirmación “will be layered later” para ciertos niveles.

### Falta concreta

- memoria por perfil real;
- separación entre preferencias, operación y conversación;
- confirmación operativa formal antes de acciones sensibles;
- métricas de misunderstanding/repair rate;
- continuidad multi-turn robusta más allá de contexto corto.

## Sprint 3 — Operador local Linux

**Cumplimiento estimado: 20%**

### Qué sí está hecho

- hay documentación de instalación y operación Linux (`scripts/install_ubuntu.sh`, `linux_doctor`, `systemd`);
- existe base de autorización/operación sensible mediante `OperationGuard`;
- existe infraestructura de auditoría y sandbox en otras áreas del proyecto.

### Brecha crítica contra el roadmap

- no encontré en el árbol revisado una implementación clara de `LinuxSystemService`;
- no encontré una implementación clara de `DocumentService` con lectura/búsqueda/resumen/citas estructuradas bajo esos nombres;
- no encontré el catálogo allowlisted de herramientas Linux seguras que el roadmap exige;
- no vi guardrails explícitos de roots permitidos / rutas sensibles en un servicio Linux local dedicado;
- no vi respuestas enriquecidas de error con causa, sugerencia, riesgo y siguiente paso para herramientas locales.

### Falta concreta

- servicio Linux-first dedicado y auditado;
- catálogo de tareas locales seguras;
- guardrails de filesystem y permisos como contrato explícito;
- trazabilidad granular por acción local;
- capa documental estructurada y citable.

## Sprint 4 — Domótica + runtime distribuido

**Cumplimiento estimado: 70%**

### Qué sí está hecho

- `RuntimeStack` compone capability map, registry, distributed manager, runtime deployer, governor, scheduler, reconciler, auto_repair, snapshots, heartbeat monitor y node health en modo persistente;
- `RuntimeNodeDeployer` filtra despliegues según heartbeats y salud de nodos;
- `StateReconciler` y `AutoRepairReconciler` existen y tienen pruebas;
- hay soporte de heartbeat, service registry y nodos simulados;
- existen módulos de domótica (`assistant/home/*`).

### Qué falta para cerrarlo

- la reconciliación no clasifica severidad ni prioridad, sólo produce issues lineales;
- auto-repair sólo corrige mismatches simples de versión y no maneja flapping, errores encadenados o restauración progresiva segura;
- no vi trazabilidad enriquecida de reconciliación por severidad/política;
- no vi soak tests largos ni chaos tests focalizados en fallos parciales prolongados;
- la domótica multi-dispositivo y las confirmaciones críticas siguen incompletas frente al roadmap.

### Falta concreta

- taxonomía de fallos distribuida;
- repair policy por severidad;
- secuencias/rutinas domésticas más completas;
- soak/fault-injection prolongados;
- mejor explicación de rechazo de nodos en capa de control plane/operación.

## Sprint 5 — Kernel estructural

**Cumplimiento estimado: 45%**

### Qué sí está hecho

- existen `MissionPlanner`, `ReflectionGate`, planner genome-aware, heurísticas y meta-heurísticas;
- `GenomeBuilder`, `GenomeLibrary` y `HeuristicSelector` forman una base real para ranking/selección;
- hay tests para planner, heurísticas, meta-heurísticas y genome.

### Qué falta de forma crítica

- `MissionPlanner` del supervisor sigue siendo muy básico: crea pasos lineales desde agentes seleccionados;
- `ReflectionGate` es explícitamente básica y concatena resultados sin verificación por tipo de misión;
- el planner genome-aware enriquece metadata y puede prefijar `decompose_problem`, pero no hace replan real ni comparación robusta de estrategias fallidas/exitosas;
- no vi política de reintento/replaneamiento fuerte;
- no vi verificación de completitud contra plan e intención a nivel operativo real.

### Falta concreta

- replan/fallback real;
- rationale de heurística más fuerte;
- reflection por tipo de misión;
- cierre entre plan emitido, ejecución parcial y validación final;
- uso histórico más agresivo de experiencia para evitar estrategias de bajo rendimiento.

## Sprint 6 — Aprendizaje gobernado

**Cumplimiento estimado: 45%**

### Qué sí está hecho

- existe `EvolutionGovernor`;
- existen policy, authorization, change approval y deployment guard;
- existe `FitnessEngine`;
- existe rollout/rollback distribuido básico;
- existen módulos de hipótesis, experimentación, evaluación, theory y trainer.

### Qué falta para el objetivo del roadmap

- no observé un pipeline end-to-end único y claramente orquestado que cierre observación → hipótesis → evaluación → aprobación → rollout → observación → rollback/promoción;
- no observé sandbox experimental fuertemente aislado y explicitado como frontera de seguridad del roadmap;
- no vi reportes técnicos automáticos consolidados de cambio, mejora, riesgo y rollback;
- aunque hay fitness, todavía no se ve plenamente gobernado por evidencia temporal/clase de misión como pide el roadmap.

### Falta concreta

- pipeline evolutivo orquestado de punta a punta;
- sandbox de experimentación más rígido;
- reportes automáticos técnicos;
- métricas comparativas pre/post cambio más integradas a la operación.

## Incumplimientos directos del requisito “Linux-first y nada para Windows”

### Evidencia encontrada

- `desktop/windows/README.md` describe un cliente de escritorio enterprise para Windows, con `electron-builder`, `.exe` y `.msi`.
- `desktop/windows/package.json` define `npm run dist` para construir binarios Windows.
- `.github/workflows/windows-desktop-release.yml` compila instaladores en `windows-latest`.
- `assistant/README.md` promociona explícitamente el “Windows desktop shell”.

### Conclusión

Si la directiva vigente es que **no debe quedar nada para Windows**, entonces habría que:

1. eliminar `desktop/windows/` del producto activo o moverlo fuera del repo principal;
2. eliminar `.github/workflows/windows-desktop-release.yml`;
3. limpiar menciones a Windows del README principal;
4. revisar tests de integridad que hoy permiten esa ruta (`desktop/windows/`).

## Resumen de lo que sí considero maduro (95%–100%)

- auditoría inmutable básica: **98%**;
- despliegue Linux con `systemd`: **97%**;
- gobernanza evolutiva base (`policy + authorization + guard`): **95%**;
- reconciliación/auto-repair distribuido básico: **95%**.

## Resumen de lo que todavía falta

### Para cerrar arquitectura

- mover ownership real desde `assistant/core` y partes de `assistant/runtime` hacia el centro propuesto;
- formalizar contratos de ownership, eventos y rollback por feature.

### Para cerrar Sprint 1

- estados formales de voz;
- telemetría STT/TTS;
- manejo explícito de errores y silencios;
- pruebas Linux reales más robustas.

### Para cerrar Sprint 2

- memoria por perfil real;
- gobernanza de recencia/utilidad/expiración;
- confirmación operativa formal;
- multi-turn menos frágil.

### Para cerrar Sprint 3

- operador Linux local dedicado;
- herramientas allowlisted y auditadas;
- roots seguros/rutas sensibles;
- errores recuperables con guía;
- documentos con citas estructuradas.

### Para cerrar Sprint 4

- severidad/prioridad en reconciliación;
- auto-repair para flapping y fallos encadenados;
- soak/chaos tests largos;
- domótica multi-dispositivo más gobernada.

### Para cerrar Sprint 5

- replan real;
- reflection útil por misión;
- verificación de completitud;
- histórico de efectividad de heurísticas con peso operativo.

### Para cerrar Sprint 6

- pipeline evolutivo completo y visible;
- sandbox fuerte;
- reportes automáticos;
- fitness más robusto por evidencia temporal y tipo de misión.


## Opinión técnica del repositorio

### Lo mejor del repo hoy

- tiene ambición arquitectónica real y ya no es sólo un prototipo pequeño;
- sí existe una base seria en auditoría, control del cambio, deployment Linux, runtime distribuido y trazabilidad;
- el proyecto ya contiene suficientes módulos y pruebas como para evolucionar hacia un sistema operativo real, no sólo demo.

### Lo que más me preocupa

- hay dispersión arquitectónica: conviven varios “centros” (`core`, `runtime`, `supervisor`, `cognitive_kernel`, `interface`), lo que hace difícil endurecer comportamiento real;
- el roadmap promete más madurez de la que hoy se ve en voz, memoria gobernada y operador Linux local;
- la contradicción Linux-first vs Windows sigue abierta y ensucia foco, CI y narrativa de producto;
- parte del stack de voz todavía depende demasiado del entorno y de librerías no siempre disponibles, lo que es mala señal para operación diaria.

### Mi opinión franca

**El repositorio tiene buena base y buen potencial, pero todavía lo considero en estado “pre-operación seria” más que en estado “casi listo para operar al 98%”.**

Mi lectura como equipo senior sería:

- **arquitectura**: prometedora, pero aún necesita recentrado y ownership más claro;
- **backend/runtime**: ya tiene piezas útiles y algunas bastante maduras;
- **operación real Linux-first**: todavía incompleta;
- **producto conversacional**: útil como base, no aún como sistema robusto de uso diario intensivo.

## Estimación para llegar a ~98% operativo real

### Respuesta corta

**Si el equipo deja de abrir frentes nuevos, elimina el frente Windows del repo principal y se concentra sólo en consolidación Linux-first, mi estimación es de entre 10 y 16 semanas de trabajo senior disciplinado** para acercarse a un estado **~98% operativo real**.

### Supuestos de la estimación

Esta estimación supone:

- 1 equipo pequeño pero senior, con capacidad de tocar arquitectura, backend, runtime, pruebas e integración;
- foco casi exclusivo en consolidación, no en features nuevas;
- ambiente Linux objetivo definido y estable;
- acceso real a hardware/audio o al menos a un entorno reproducible para validar voz;
- disciplina para cerrar de verdad Sprint 0, 1, 2 y 3 antes de vender Sprint 5/6 como maduros.

### Desglose realista por bloques

#### Bloque 1 — Cerrar contradicción Linux-first y recentrar arquitectura (1–2 semanas)

Objetivo:

- sacar Windows del camino principal;
- fijar ownership arquitectónico;
- dejar claro qué módulos son core real y cuáles son adapters.

Necesario porque:

- mientras el repo siga diciendo Linux-first pero manteniendo shell Windows, el foco seguirá dividido.

#### Bloque 2 — Endurecer voz/runtime para operación diaria (2–4 semanas)

Objetivo:

- contrato de estados de voz;
- recovery de STT/TTS;
- telemetría operativa real;
- pruebas reproducibles en Linux.

Este bloque es crítico porque:

- si voz y loop de interacción fallan, el sistema no se percibe “98% operativo” aunque otras capas estén bien.

#### Bloque 3 — Conversación útil + memoria gobernada (2–3 semanas)

Objetivo:

- memoria por perfil real;
- multi-turn menos frágil;
- confirmaciones claras para acciones sensibles;
- reducción de respuestas demasiado literales o rígidas.

#### Bloque 4 — Operador Linux local seguro y auditable (2–3 semanas)

Objetivo:

- implementar de verdad el catálogo de herramientas Linux seguras;
- errores con recuperación guiada;
- guardrails de rutas/permisos/privilegios;
- trazabilidad por acción local.

Este es uno de los mayores gaps actuales del roadmap.

#### Bloque 5 — Robustez distribuida y planner útil de verdad (2–3 semanas)

Objetivo:

- severidad/reintentos/reparación más inteligente en distribuido;
- replan/reflection/verificación más útiles;
- pruebas más largas y de degradación.

#### Bloque 6 — Hardening final + soak + criterios operativos (1–2 semanas)

Objetivo:

- soak tests;
- runbooks;
- métricas/SLO visibles;
- drill de recovery;
- validación final sobre escenarios reales.

### Qué sería “98% operativo real” en términos prácticos

Para mí, el repo recién podría llamarse **~98% operativo real** cuando cumpla al menos esto:

- la voz no se rompe por silencio, transcript vacío o caída temporal de STT/TTS;
- el asistente mantiene contexto útil y no guarda memoria basura indiscriminada;
- el operador Linux local ejecuta acciones seguras, auditadas y explicables;
- la capa distribuida se degrada y recupera con criterios visibles;
- el planner no sólo “arma pasos”, sino que verifica, reintenta y deja rationale utilizable;
- las métricas operativas permiten detectar regressions sin adivinar;
- existe una ruta clara de rollback y recovery probada.

### Mi estimación por probabilidad

- **Escenario muy disciplinado:** 10–12 semanas.
- **Escenario realista:** 12–16 semanas.
- **Escenario con dispersión, nuevas features o cambios de foco:** más de 16 semanas.

### Principal riesgo para no llegar a ese 98%

El mayor riesgo no es técnico puro, sino de enfoque:

**seguir agregando módulos/capacidades nuevas antes de cerrar bien voz, memoria, operador Linux y trazabilidad operativa.**

## Validaciones ejecutadas para respaldar la auditoría

### Comandos ejecutados

- conteo programático de archivos/líneas revisadas;
- búsqueda de referencias Windows en el repo;
- ejecución de pruebas clave:
  - `pytest -q tests/unit/test_runtime_control_plane.py tests/unit/test_state_reconciler.py tests/unit/test_auto_repair_reconciler.py tests/integration/test_evolution_governor.py tests/integration/test_runtime_stack_reconciliation_cycle.py` → **7 pruebas pasaron**;
  - `pytest -q tests/unit/test_conversation_runtime.py ...` → no pudo completar por falta de dependencia `sounddevice` en el entorno.

## Dictamen final

### Qué puedo afirmar con seguridad

- **No hay ningún sprint completo del roadmap que hoy esté entre 95% y 100%.**
- **Sí hay subcapacidades entre 95% y 100%**, principalmente auditoría, despliegue Linux `systemd`, governance base y reconciliación/auto-repair básico.
- **El repositorio incumple el criterio “nada para Windows”**, porque aún contiene producto, CI y documentación Windows explícitos.

### Recomendación priorizada

1. cerrar primero la contradicción Linux-first vs Windows;
2. convertir Sprint 3 en prioridad real, porque el operador Linux-first aún está muy por detrás del roadmap;
3. endurecer Sprint 1 antes de seguir prometiendo conversación avanzada;
4. usar Sprint 0 como disciplina obligatoria para recentrar ownership arquitectónico.
