# ExecutionContext Contract

## Propósito

`ExecutionContext` es el contrato canónico del ciclo ejecutivo de AVI.

Toda solicitud que entre al sistema y sea procesada por el Supervisor debe vivir dentro de este contexto.

No deben existir caminos paralelos con estado suelto, dicts ad hoc o variables ocultas como fuente de verdad.

---

## Rol del contrato

`ExecutionContext` debe:

- transportar el estado de la solicitud;
- contener las decisiones ejecutivas intermedias;
- registrar auditoría por etapa;
- permitir ensamblado final reproducible;
- servir como interfaz estable entre supervisor, agentes, tools, reflection, memory y response.

---

## Estructura canónica

## 1. Request envelope

### `NormalizedRequest`

Campos mínimos:

- `request_id: str`
- `session_id: str`
- `user_id: str`
- `user_role`
- `source: str`
- `raw_text: str`
- `normalized_text: str`
- `metadata: dict[str, Any]`
- `approval_granted: bool`

### Reglas

- `request_id` debe ser único por solicitud.
- `session_id` debe permitir continuidad multi-turn.
- `source` identifica el adapter (`voice`, `cli`, `api`, etc.).
- `raw_text` conserva entrada original.
- `normalized_text` se usa para decisión del núcleo.
- `metadata` debe ser serializable.

---

## 2. Decisiones ejecutivas internas

### `MissionClassificationResult`

Este tipo congela el resultado oficial de clasificación de misión.

Campos requeridos:

- `mission_type`
- `confidence: float`
- `entities: dict[str, Any]`
- `risk_level: int`
- `reasoning_trace: list[str]` recomendado

Semántica:

- expresa qué tipo de misión cree el supervisor que está resolviendo;
- expresa con qué confianza fue clasificada;
- deja rastro de entidades extraídas y riesgo base de operación.

### `ExecutionPolicyDecision`

Este tipo congela la decisión oficial de política de ejecución.

Campos requeridos:

- `mission_type`
- `selected_agents: list[str]`
- `allowed_tools: list[str]`
- `planning_required: bool`
- `reflection_required: bool`
- `authorization_level_required`
- `memory_scope`
- `output_mode: str`
- `authorization_reason: str`
- `authorization_scope: str`
- `authorization_reversible: str | bool`

Semántica:

- define cómo debe ejecutarse la misión;
- define qué agentes y tools quedan habilitados;
- define si el flujo exige planning, reflection o nivel de autorización adicional.

### `AuthorizationDecision`

Debe anexarse de forma explícita al contexto antes de ejecutar acciones sensibles.

### `MemoryWriteDecision`

Debe expresar:

- si se escribe memoria o no;
- qué scope aplica;
- qué records se proponen;
- por qué se permite o se rechaza.

---

## 3. Etapas de ejecución soportadas

`ExecutionContext` debe poder cargar ordenadamente:

1. request normalizado
2. clasificación
3. policy
4. autorización
5. plan
6. tareas a agentes
7. resultados de agentes
8. tools ejecutadas y outputs
9. reflection/verificación
10. decisión de memoria
11. respuesta final
12. envelope de salida
13. auditoría completa

---

## 4. Invariantes obligatorios

### Invariante 1

No puede resolverse policy si no existe clasificación.

### Invariante 2

No puede ejecutarse una acción sensible si falta `AuthorizationDecision` cuando aplica.

### Invariante 3

No puede escribirse memoria persistente si la decisión de memoria no fue registrada.

### Invariante 4

La respuesta final debe poder reconstruirse desde el contexto y su auditoría.

### Invariante 5

`audit_log` no admite entradas vacías y debe registrar hitos del ciclo ejecutivo.

---

## 5. Failure contract

Si una etapa falla:

- el contexto debe conservar el último estado válido;
- debe registrarse auditoría de fallo;
- el error debe poder mapearse a una respuesta operativa o técnica;
- no deben perderse `request_id`, `session_id` ni el estado previo confirmado.

---

## 6. Audit contract

Cada etapa ejecutiva debería añadir al menos un evento de auditoría semántico, por ejemplo:

- `request.normalized`
- `mission.classified`
- `execution.policy_resolved`
- `authorization.checked`
- `planner.plan_created`
- `tasks.delegated`
- `agents.executed`
- `tools.executed`
- `reflection.completed`
- `memory.updated`
- `response.built`
- `output.formatted`

---

## 7. Extension contract

Cambios futuros al contexto deben seguir estas reglas:

- agregar campos opcionales o nuevas estructuras tipadas;
- evitar romper el significado de campos existentes;
- no introducir blobs opacos sin contrato;
- mantener compatibilidad con response builder, tools y supervisor.

---

## 8. Relación con el estado actual del código

El código actual ya contiene una base útil en `assistant/orchestration/execution_context.py`, pero este documento congela la forma objetivo para Sprint 0.

Si el código actual difiere de este contrato:

- prevalece este contrato como rumbo objetivo;
- los siguientes sprints deben converger el código hacia este documento.
