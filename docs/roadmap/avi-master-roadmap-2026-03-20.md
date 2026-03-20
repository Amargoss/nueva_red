# AVI — Roadmap maestro extremadamente detallado (2026-03-20)

## 0. Propósito de este documento

Este documento fija el rumbo oficial de desarrollo de AVI a partir de ahora.

Su objetivo no es “proponer ideas”, sino definir una guía de ejecución real para construir AVI como:

> **una plataforma cognitiva multi-agente auto-extensible con ejecución de herramientas, memoria persistente, interacción por voz y sistema de autorización administrativa para modificación del sistema**.

Este roadmap reemplaza la improvisación, prohíbe el código “de ejemplo” y obliga a que cada sprint deje piezas completas, integrables, testeadas y coherentes con la arquitectura final.

---

## 1. Regla central de desarrollo de AVI

## 1.1 No más código de ejemplo

Todo código nuevo debe ser:

- completo;
- funcional;
- coherente con la arquitectura final;
- preparado para módulos futuros;
- con contratos claros entre componentes;
- con validaciones, manejo de errores y tests.

## 1.2 No más desvíos por interfaz

Las interfaces son adapters. El centro del sistema es:

- `supervisor`
- `agents`
- `tools`
- `memory`
- `authorization`
- `skill builder`
- `api-first core`

Voz, CLI, web, panel admin o cualquier otra entrada/salida son capas externas.

## 1.3 Cada sprint debe responder seis preguntas antes de tocar código

1. ¿Pertenece al core, a un agente, a una tool, a memory, a authorization o a un adapter?
2. ¿Qué contrato expone?
3. ¿Qué dependencias nuevas introduce?
4. ¿Qué módulos futuros pueden reutilizarlo?
5. ¿Cómo se testea?
6. ¿Cómo se integra sin romper el resto?

## 1.4 No más módulos rápidos para rehacer después

Si se crea un módulo, debe nacer con:

- interfaz clara;
- tipado;
- estructura limpia;
- separación de responsabilidades;
- tests unitarios;
- diseño extensible.

## 1.5 Toda acción sensible debe pasar por política

Esto aplica especialmente a:

- crear skills;
- instalar cosas;
- modificar archivos;
- cambiar configuración;
- autoinyectar capacidades;
- ejecutar tareas que cambien estado del sistema.

Siempre debe pasar por:

- clasificación de riesgo;
- nivel de autorización;
- explicación;
- aprobación cuando aplique;
- auditoría;
- reversión.

## 1.6 No se agregan módulos porque sí

Un módulo nuevo sólo entra si:

- encaja en el roadmap oficial;
- tiene dueño arquitectónico claro;
- expone contrato concreto;
- evita duplicar responsabilidad ya existente.

---

## 2. Resultado final esperado

Cuando AVI esté terminado, debe poder:

- conversar por voz;
- razonar con múltiples agentes;
- ejecutar herramientas;
- consultar internet;
- escribir código;
- analizar datos;
- recordar conversaciones;
- crear habilidades nuevas;
- auto-extenderse bajo gobernanza;
- pedir autorización antes de cambios críticos;
- registrar todas las acciones.

### 2.1 Definición final del sistema

AVI debe ser:

- un sistema cognitivo multi-agente;
- con supervisor ejecutivo real;
- con memoria persistente y gobernada;
- con ejecución segura de tools;
- con skill builder controlado;
- con autorización administrativa y reversión;
- con adapters externos desacoplados.

---

## 3. Principio rector: el Supervisor debe convertirse en un sistema operativo ejecutivo

El Supervisor ya no puede ser un router de prompts.

El Supervisor debe convertirse en el **cerebro ejecutivo** del sistema y asumir estas decisiones de forma explícita:

- clasificar la misión;
- aplicar política;
- decidir el modo de ejecución;
- delegar tareas;
- controlar tools;
- gestionar autorización;
- decidir reflexión/verificación;
- decidir memoria;
- ensamblar la respuesta final.

### 3.1 Responsabilidades indelegables del Supervisor

El Supervisor es responsable de:

- construir el `ExecutionContext` canónico;
- determinar intención/misión/capacidad requerida;
- seleccionar política de ejecución;
- decidir si el problema va a agentes, tools, memory o skill builder;
- controlar si un paso requiere aprobación;
- determinar si se escribe memoria o no;
- activar reflection/verificación;
- consolidar la respuesta final y la auditoría.

### 3.2 Lo que NO debe hacer el Supervisor

El Supervisor no debe:

- contener implementación interna de tools;
- tomar decisiones propias de adapters;
- mezclar persistencia concreta con lógica de policy;
- ejecutar hacks de interfaz;
- hacer lógica de memoria como variables sueltas;
- esconder reglas de autorización dentro de código ad hoc.

---

## 4. Arquitectura maestra objetivo

## 4.1 Núcleo prioritario

La arquitectura objetivo queda definida así:

### A. Executive Core

- `assistant/supervisor/`
- `assistant/orchestration/`
- `assistant/response/`
- `assistant/api/` (si aplica)

### 4.1.1 Regla de subordinación del Cognitive Kernel

`CognitiveKernel` puede existir como motor operativo, scheduler o execution layer, pero queda explícitamente fuera de la autoridad ejecutiva final.

Regla oficial:

- `SupervisorKernel` = único cerebro ejecutivo;
- `CognitiveKernel` = worker subordinado de ejecución y scheduling;
- si `CognitiveKernel` resuelve una ruta, esa resolución debe estar dentro de policy/ownership definido por el supervisor o dentro de una compatibilidad en retirada;
- queda prohibido evolucionar `CognitiveKernel` como segundo centro soberano de autorización, memoria, reflection, tools o respuesta final.

### B. Cognitive Workers

- `assistant/agents/`
- `assistant/planning/`
- `assistant/reflection/`
- `assistant/learning/` (sólo cuando pase gobernanza)

### C. Controlled Capabilities

- `assistant/tools/`
- `assistant/authorization/`
- `assistant/security/`
- `assistant/skills/`

### D. Memory Plane

- `assistant/memory/`
- stores persistentes y políticas de promoción/expiración/borrado

### E. Outer Adapters

- voz
- CLI
- API HTTP
- UI futura
- integraciones domóticas

## 4.2 Regla de ownership por carpetas

### Supervisor

Debe poseer:

- clasificación;
- política;
- plan ejecutivo;
- delegación;
- reflection;
- memoria decisional;
- respuesta final.

### Agents

Deben poseer:

- razonamiento especializado;
- descomposición de tareas;
- salidas estructuradas;
- propuestas al supervisor, no decisiones finales.

### Tools

Deben poseer:

- contratos de entrada/salida;
- ejecución acotada;
- manejo de errores;
- nivel de riesgo;
- trazabilidad.

### Memory

Debe poseer:

- persistencia;
- score de utilidad;
- recencia;
- promoción;
- expiración;
- borrado selectivo.

### Authorization

Debe poseer:

- clasificación de riesgo;
- política;
- aprobación;
- auditoría;
- rollback/reversión lógica.

### Adapters

Sólo deben poseer:

- traducción de entrada;
- transporte;
- serialización;
- rendering;
- streaming.

---

## 5. Contratos obligatorios por componente nuevo

Todo componente nuevo debe declarar explícitamente:

- nombre del dueño arquitectónico;
- responsabilidad única;
- contrato público;
- errores esperables;
- dependencias internas;
- dependencias externas;
- estrategia de test;
- impacto en auditoría;
- impacto en autorización;
- criterio de reversión si cambia estado.

### 5.1 Plantilla mínima de contrato

Cada nuevo módulo debe poder responder:

- **Input contract**: qué entra;
- **Output contract**: qué sale;
- **Failure contract**: cómo falla;
- **Audit contract**: qué registra;
- **Authorization contract**: qué policy toca;
- **Extension contract**: cómo se amplía sin romper consumidores.

---

## 6. Método obligatorio de trabajo por sprint

Cada sprint debe quedar documentado con esta estructura fija:

## A. Objetivo arquitectónico

Qué parte del sistema se construye o endurece.

## B. Archivos exactos

Qué se crea, modifica, congela o elimina.

## C. Código completo

Nada de bases vacías, mocks engañosos o TODOs estructurales.

## D. Validación

Como mínimo:

- `python -m compileall assistant`
- tests unitarios
- tests de integración si aplica
- verificación de imports y contratos

## E. Criterio de aceptación

Cómo se verifica que el sprint está realmente terminado.

---

## 7. Macro-etapas del programa

## Etapa A — Consolidación del cerebro ejecutivo

Objetivo:

- transformar Supervisor + ExecutionContext + policies en el centro real del sistema.

Incluye:

- clasificación robusta;
- execution policy;
- delegación;
- reflection útil;
- ensamblado de respuesta;
- memory policy;
- autorización bien integrada.

## Etapa B — Operación Linux-first real

Objetivo:

- convertir AVI en un operador local Linux seguro, auditable y utilizable.

Incluye:

- voz robusta;
- operador Linux;
- tools seguras;
- errores recuperables;
- trazabilidad;
- persistencia/recovery.

## Etapa C — Multi-agente + planner + distribuido

Objetivo:

- lograr ejecución multi-step real con planner, verificación y degradación controlada.

Incluye:

- planner fuerte;
- reflection por misión;
- runtime distribuido;
- replan;
- soak/degradación.

## Etapa D — Skill builder + auto-extensión gobernada

Objetivo:

- permitir creación/evolución de capacidades sin perder control administrativo.

Incluye:

- skill builder;
- aprobación;
- sandbox;
- rollout;
- rollback;
- reportes.

---

## 8. Roadmap maestro por sprints

## Sprint 0 — Congelación de arquitectura y contratos

### Objetivo arquitectónico

Convertir la arquitectura objetivo en regla operativa y cortar la dispersión actual.

### Resultado esperado

- ownership claro por módulos;
- contratos base escritos;
- checklist de PR obligatorio;
- mapa de dependencias permitido;
- definición oficial de adapters vs core.

### Archivos exactos

Crear o actualizar:

- `docs/roadmap/avi-master-roadmap-2026-03-20.md`
- `docs/architecture/supervisor-executive-core.md`
- `docs/protocols/execution-context-contract.md`
- `docs/protocols/authorization-decision-contract.md`
- `docs/protocols/tool-contract.md`
- `docs/protocols/memory-policy-contract.md`
- `docs/decisions/ADR-006-supervisor-executive-core-ownership.md`
- `.github/pull_request_template.md`

Referencias de Sprint 0:

- `docs/architecture/supervisor-executive-core.md`
- `docs/protocols/execution-context-contract.md`
- `docs/protocols/authorization-decision-contract.md`
- `docs/protocols/tool-contract.md`
- `docs/protocols/memory-policy-contract.md`
- `docs/decisions/ADR-006-supervisor-executive-core-ownership.md`
- `.github/pull_request_template.md`

Congelar conceptualmente:

- `assistant/core/pipeline_service.py` como legacy path a descomponer;
- lógica central en adapters.

### Trabajo técnico

1. Definir `ExecutionContext` como contrato único de solicitud.
2. Definir `MissionClassificationResult`.
3. Definir `ExecutionPolicyDecision`.
4. Definir `ToolExecutionRequest` y `ToolExecutionResult`.
5. Definir `AuthorizationDecision` canónico.
6. Definir `MemoryWriteDecision`.
7. Escribir ADR corta de ownership por carpeta.

### Validación

- documentación consistente;
- referencias cruzadas correctas;
- ningún contrato contradice el roadmap.

### Criterio de aceptación

- cualquier PR nuevo puede clasificarse inequívocamente;
- se puede decir exactamente dónde vive cada responsabilidad.

---

## Sprint 1 — Supervisor Executive Kernel

### Objetivo arquitectónico

Hacer que `supervisor/` sea el sistema operativo ejecutivo real.

### Resultado esperado

El Supervisor debe:

- normalizar request;
- clasificar misión;
- resolver policy;
- delegar tareas;
- decidir uso de tools;
- decidir autorización;
- decidir reflection;
- decidir memoria;
- ensamblar respuesta final.

### Archivos exactos

Trabajar prioritariamente en:

- `assistant/supervisor/supervisor_kernel.py`
- `assistant/supervisor/request_normalizer.py`
- `assistant/supervisor/mission_classifier.py`
- `assistant/supervisor/execution_policy.py`
- `assistant/supervisor/task_delegator.py`
- `assistant/supervisor/authorization_gate.py`
- `assistant/supervisor/reflection_gate.py`
- `assistant/response/response_builder.py`
- `assistant/orchestration/execution_context.py`

Posibles archivos nuevos:

- `assistant/supervisor/memory_gate.py`
- `assistant/supervisor/tool_gate.py`
- `assistant/supervisor/result_assembler.py`

### Trabajo técnico detallado

1. Convertir `ExecutionContext` en el contenedor oficial del ciclo de ejecución.
2. Separar claramente:
   - normalización;
   - clasificación;
   - policy;
   - delegación;
   - ejecución;
   - reflection;
   - response assembly.
3. Formalizar las decisiones del supervisor como tipos y no como dicts libres.
4. Hacer que toda decisión agregue auditoría estructurada.
5. Introducir `memory_write_allowed`, `tool_execution_allowed`, `requires_confirmation`, `requires_approval` como campos de decisión explícita.
6. Prohibir que el supervisor ejecute tools directamente sin pasar por contracts.

### Tests mínimos

- clasificación de misión;
- resolución de policy;
- delegación por tipo de misión;
- bloqueo/autorización de acciones sensibles;
- reflection activada/desactivada según policy;
- respuesta final armada desde resultados parciales.

### Criterio de aceptación

- el supervisor puede procesar una misión de principio a fin con decisiones explícitas y auditables;
- los adapters sólo invocan al supervisor, no contienen lógica central.

---

## Sprint 2 — Tool Control Plane

### Objetivo arquitectónico

Convertir `tools/` en una capa controlada y segura, no en llamadas dispersas.

### Resultado esperado

Toda tool debe tener:

- contrato claro;
- clasificación de riesgo;
- validación de input;
- validación de output;
- errores estructurados;
- auditoría;
- integración con authorization.

### Archivos exactos

Trabajar en:

- `assistant/tools/tool_registry.py`
- `assistant/tools/tool_executor.py`
- `assistant/authorization/operation_guard.py`
- `assistant/authorization/permission_models.py`
- `assistant/authorization/role_models.py`
- `assistant/security/audit.py`

Nuevos probables:

- `assistant/tools/contracts.py`
- `assistant/tools/risk_classifier.py`
- `assistant/tools/tool_models.py`
- `assistant/tools/tool_errors.py`

### Trabajo técnico detallado

1. Registrar tools como capacidades declarativas.
2. Cada tool define:
   - nombre;
   - input schema;
   - output schema;
   - risk level;
   - approval policy;
   - audit payload mínimo.
3. El ejecutor debe rechazar tools no registradas o mal validadas.
4. Las acciones sensibles deben devolver explicabilidad clara.
5. Ninguna tool puede modificar estado sin clasificación y autorización.

### Tests mínimos

- tool permitida;
- tool bloqueada;
- tool que requiere aprobación;
- validación de input inválido;
- error estructurado;
- auditoría generada.

### Criterio de aceptación

- toda tool nueva entra al sistema por contrato, no por atajo.

---

## Sprint 3 — Memory plane gobernado

### Objetivo arquitectónico

Pasar de memoria de contexto simple a memoria útil, gobernada y persistente.

### Resultado esperado

Separar claramente:

- memoria conversacional;
- memoria de preferencias;
- memoria operativa;
- memoria estratégica.

### Archivos exactos

Trabajar en:

- `assistant/memory/conversation_memory.py`
- `assistant/memory/episodic_memory.py`
- `assistant/memory/strategic_memory.py`
- `assistant/memory/memory_writer.py`
- `assistant/persistence/sqlite_store.py`
- `assistant/persistence/json_store.py`

Nuevos probables:

- `assistant/memory/profile_memory.py`
- `assistant/memory/memory_policy.py`
- `assistant/memory/memory_scores.py`
- `assistant/memory/memory_cleanup.py`
- `assistant/memory/contracts.py`

### Trabajo técnico detallado

1. Introducir score de utilidad.
2. Introducir score de recencia.
3. Definir políticas de expiración.
4. Definir borrado selectivo.
5. Hacer que el supervisor decida si una interacción se persiste o no.
6. Evitar guardar ruido por defecto.

### Tests mínimos

- promoción a memoria persistente;
- expiración;
- borrado selectivo;
- separación por tipo de memoria;
- decisiones del supervisor sobre escritura.

### Criterio de aceptación

- la memoria mejora continuidad real sin convertirse en acumulación caótica.

---

## Sprint 4 — Operador Linux local seguro

### Objetivo arquitectónico

Construir el operador Linux-first real, auditado y usable.

### Resultado esperado

AVI debe poder:

- inspeccionar estado local seguro;
- leer archivos permitidos;
- consultar logs permitidos;
- hacer diagnósticos controlados;
- ejecutar acciones locales de bajo riesgo;
- explicar cualquier bloqueo.

### Archivos exactos

Nuevos recomendados:

- `assistant/tools/linux_system_tool.py`
- `assistant/tools/document_tool.py`
- `assistant/tools/filesystem_tool.py`
- `assistant/tools/process_tool.py`
- `assistant/tools/network_diagnostic_tool.py`
- `assistant/tools/linux_policy.py`

Trabajar también en:

- `assistant/authorization/operation_guard.py`
- `assistant/security/audit.py`
- `assistant/response/response_builder.py`

### Trabajo técnico detallado

1. Definir roots seguros permitidos.
2. Bloquear rutas sensibles.
3. Estandarizar lectura segura de archivos.
4. Estandarizar inspección de procesos y servicios aprobados.
5. Devolver errores con:
   - causa;
   - sugerencia;
   - riesgo;
   - siguiente paso.
6. Emitir auditoría por acción local.

### Tests mínimos

- acceso permitido a root seguro;
- bloqueo de ruta sensible;
- lectura de documentos permitidos;
- acción Linux que requiere aprobación;
- error recuperable;
- auditoría completa.

### Criterio de aceptación

- AVI es útil en Linux local sin volverse peligroso.

---

## Sprint 5 — Voice runtime como adapter serio

### Objetivo arquitectónico

Hacer que voz sea un adapter robusto y no el centro del sistema.

### Resultado esperado

- la voz entra por contrato;
- el supervisor procesa;
- la salida vuelve por el adapter;
- hay estados de sesión claros;
- fallos de STT/TTS no rompen el sistema.

### Archivos exactos

Trabajar en:

- `assistant/runtime/conversation_runtime.py`
- `assistant/audio/gateway.py`
- `assistant/audio/providers.py`
- `assistant/audio/vad.py`
- `assistant/interface/voice.py`

Nuevos probables:

- `assistant/audio/contracts.py`
- `assistant/audio/session_state.py`
- `assistant/audio/voice_metrics.py`

### Trabajo técnico detallado

1. Definir estados oficiales de sesión de voz.
2. Separar claramente VAD, STT, TTS y session flow.
3. Hacer recovery explícito ante transcript vacío.
4. Medir latencia STT/TTS.
5. Hacer que la voz dependa del supervisor y no de lógica lateral.

### Tests mínimos

- audio vacío;
- silencio repetido;
- transcript vacío;
- fallo STT;
- fallo TTS;
- cierre de sesión;
- follow-up válido.

### Criterio de aceptación

- el adapter de voz es confiable y desacoplado del núcleo.

---

## Sprint 6 — Planner + Reflection + Verification

### Objetivo arquitectónico

Convertir planning/reflection en una capacidad ejecutiva real.

### Resultado esperado

- planes multi-step;
- replan;
- fallback;
- comparación de estrategias;
- verificación por misión;
- rationale de decisiones.

### Archivos exactos

Trabajar en:

- `assistant/planning/planner.py`
- `assistant/planning/heuristics/*`
- `assistant/planning/meta_heuristics/*`
- `assistant/supervisor/planner.py`
- `assistant/supervisor/reflection_gate.py`
- `assistant/reflection/critic.py`
- `assistant/genome/*`

Nuevos probables:

- `assistant/supervisor/verification_gate.py`
- `assistant/planning/contracts.py`
- `assistant/planning/plan_validator.py`

### Trabajo técnico detallado

1. Pasar de plan lineal a plan comparativo.
2. Permitir replan cuando un paso falla.
3. Integrar heurísticas con evidencia histórica.
4. Hacer reflection por tipo de misión.
5. Verificar resultados contra intención y plan emitido.

### Tests mínimos

- plan multi-step;
- replan por fallo;
- reflection por tipo de misión;
- heurística seleccionada con rationale;
- verificación de completitud.

### Criterio de aceptación

- planner y reflection dejan de ser decorativos y pasan a gobernar ejecución real.

---

## Sprint 7 — Multi-agent mission execution

### Objetivo arquitectónico

Hacer que los agentes funcionen como workers especializados bajo control del supervisor.

### Resultado esperado

- delegación real por rol;
- coordinación multi-agent;
- resultados parciales estructurados;
- consolidación final por supervisor.

### Archivos exactos

Trabajar en:

- `assistant/agents/*.py`
- `assistant/supervisor/agent_executor.py`
- `assistant/supervisor/task_delegator.py`
- `assistant/orchestration/execution_context.py`

Nuevos probables:

- `assistant/agents/contracts.py`
- `assistant/agents/result_models.py`

### Trabajo técnico detallado

1. Definir roles y contratos de cada agente.
2. Establecer entradas/salidas estructuradas.
3. Permitir composición de resultados.
4. Evitar prompt-routing sin semántica.

### Tests mínimos

- delegación por misión;
- consolidación de resultados múltiples;
- error aislado de un agente sin caída total;
- auditoría por agente.

### Criterio de aceptación

- los agentes ayudan a ejecutar; no compiten por controlar el sistema.

---

## Sprint 8 — Runtime distribuido y degradación controlada

### Objetivo arquitectónico

Llevar el runtime distribuido a una forma operacional robusta.

### Resultado esperado

- heartbeat sólido;
- clasificación de severidad;
- selección de nodos sanos;
- auto-repair controlado;
- recuperación con estado persistente.

### Archivos exactos

Trabajar en:

- `assistant/runtime/runtime_stack.py`
- `assistant/runtime/control_plane.py`
- `assistant/distributed/state_reconciler.py`
- `assistant/distributed/auto_repair_reconciler.py`
- `assistant/distributed/runtime_deployer.py`
- `assistant/distributed/node_health.py`
- `assistant/telemetry/operations_hub.py`

Nuevos probables:

- `assistant/distributed/reconciliation_policy.py`
- `assistant/distributed/failure_taxonomy.py`
- `assistant/distributed/recovery_trace.py`

### Trabajo técnico detallado

1. Añadir severidad y prioridad a issues.
2. Añadir reintentos con límites.
3. Mejorar razones de rechazo de nodos.
4. Añadir trazas de recuperación.
5. Preparar pruebas largas de degradación y flapping.

### Tests mínimos

- mismatch simple;
- nodo degradado;
- nodo flapping;
- rollback distribuido;
- restart con estado persistente.

### Criterio de aceptación

- el runtime distribuido explica, resiste y recupera fallos esperables.

---

## Sprint 9 — Skill Builder gobernado

### Objetivo arquitectónico

Permitir creación y modificación de capacidades bajo supervisión administrativa.

### Resultado esperado

- creación de skills desde contrato;
- análisis de riesgo;
- aprobación;
- sandbox;
- despliegue;
- rollback.

### Archivos exactos

Trabajar en:

- `assistant/skills/*`
- `assistant/skills/marketplace/*`
- `assistant/governance/*`
- `assistant/executor/sandbox.py`

Nuevos probables:

- `assistant/skills/builder.py`
- `assistant/skills/builder_contracts.py`
- `assistant/skills/install_policy.py`

### Trabajo técnico detallado

1. Definir pipeline de creación de skill.
2. Integrar policy y authorization.
3. Validar manifests, firmas y contratos.
4. Habilitar rollback de skill.
5. Auditar cada cambio.

### Tests mínimos

- skill válida;
- skill inválida;
- skill bloqueada por policy;
- skill aprobada;
- rollback correcto.

### Criterio de aceptación

- AVI puede crecer sin perder gobernanza.

---

## Sprint 10 — API-first core y adapters externos

### Objetivo arquitectónico

Hacer que el core sea API-first y que todas las interfaces consuman el mismo núcleo.

### Resultado esperado

- API coherente;
- CLI como adapter;
- voz como adapter;
- panel admin futuro como adapter;
- contracts compartidos.

### Archivos exactos

Trabajar en:

- `assistant/interface/api.py`
- `assistant/interface/cli.py`
- `assistant/interface/voice.py`
- `assistant/main.py`

Nuevos probables:

- `assistant/api/models.py`
- `assistant/api/errors.py`
- `assistant/api/contracts.py`

### Trabajo técnico detallado

1. Unificar request/response models.
2. Asegurar que todas las interfaces llamen al mismo supervisor.
3. Prohibir lógica central específica de interfaz.
4. Documentar contratos HTTP/CLI/voz.

### Tests mínimos

- misma intención produce mismo camino ejecutivo vía API/CLI/voz;
- serialización consistente;
- errores estructurados.

### Criterio de aceptación

- cambiar de interfaz no cambia la lógica del sistema.

---

## Sprint 11 — Hardening, soak, recovery y release criteria

### Objetivo arquitectónico

Cerrar AVI como sistema operable y gobernable.

### Resultado esperado

- SLO mínimos definidos;
- soak tests;
- recovery drills;
- runbooks;
- release checklist;
- rollback probado.

### Archivos exactos

Trabajar en:

- `docs/runbooks/*`
- `docs/reports/*`
- `assistant/telemetry/*`
- suites de tests de integración/chaos/load

Nuevos probables:

- `docs/runbooks/recovery-drill.md`
- `docs/runbooks/linux-operator-runbook.md`
- `docs/reports/release-readiness-template.md`

### Trabajo técnico detallado

1. Definir KPI/SLO por subsistema.
2. Añadir validaciones pre-release.
3. Documentar fallback y rollback.
4. Hacer pruebas prolongadas reales.

### Tests mínimos

- soak test;
- recovery drill;
- rollback drill;
- release smoke suite.

### Criterio de aceptación

- AVI no sólo funciona: también se puede operar, observar y recuperar.

---

## 9. Priorización oficial

El orden oficial de trabajo queda así:

1. Sprint 0 — contratos y ownership.
2. Sprint 1 — Supervisor Executive Kernel.
3. Sprint 2 — Tool Control Plane.
4. Sprint 3 — Memory plane gobernado.
5. Sprint 4 — Operador Linux local seguro.
6. Sprint 5 — Voice adapter serio.
7. Sprint 6 — Planner + Reflection + Verification.
8. Sprint 7 — Multi-agent mission execution.
9. Sprint 8 — Runtime distribuido robusto.
10. Sprint 9 — Skill Builder gobernado.
11. Sprint 10 — API-first core + adapters.
12. Sprint 11 — Hardening final.

### 9.1 Regla de foco

No se abre un sprint posterior si el núcleo del sprint anterior sigue técnicamente abierto.

---

## 10. Checklist obligatorio para cada PR futuro

Todo PR debe responder explícitamente:

1. ¿A qué sprint pertenece?
2. ¿Qué objetivo arquitectónico toca?
3. ¿Qué archivos exactos crea, modifica, congela o elimina?
4. ¿Cuál es el contrato nuevo o afectado?
5. ¿Qué policy o authorization impacta?
6. ¿Qué auditoría agrega?
7. ¿Qué tests unitarios agrega?
8. ¿Qué tests de integración agrega?
9. ¿Qué rollback o reversión existe si rompe algo?
10. ¿Cómo ayuda al resultado final esperado?

---

## 11. Definición de “terminado” para cualquier módulo nuevo

Un módulo no se considera terminado si le falta cualquiera de estos puntos:

- contrato público claro;
- tipado suficiente;
- validación de entrada;
- manejo de errores;
- auditoría si modifica o ejecuta algo sensible;
- tests unitarios;
- integración coherente con supervisor/core;
- criterio de extensión futura.

---

## 12. Primer trabajo oficial a ejecutar desde este roadmap

## Fase inmediata de arranque

El trabajo oficial inmediato es:

### Paso 1

Cerrar Sprint 0 con contratos escritos y ownership explícito.

### Paso 2

Empezar Sprint 1 para que el Supervisor quede como sistema operativo ejecutivo real.

### Paso 3

No tocar features de interfaz ni módulos laterales hasta que:

- `ExecutionContext`
- clasificación de misión
- execution policy
- delegación
- authorization gate
- reflection gate
- memory gate
- response assembly

queden definidos como núcleo estable.

### Entregable inicial esperado

El siguiente bloque de implementación después de este roadmap debe centrarse en:

- congelar contratos del `ExecutionContext`;
- reforzar `SupervisorKernel`;
- separar `memory_gate` y `tool_gate`;
- preparar el PR checklist obligatorio.

---

## 13. Regla final de rumbo

A partir de ahora, AVI no se construye como colección de features.

AVI se construye como:

- **un núcleo ejecutivo estable**,
- **con capacidades controladas**,
- **con memoria gobernada**,
- **con autorización explícita**,
- **con adapters externos desacoplados**.

Ese es el rumbo oficial.
