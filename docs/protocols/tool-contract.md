# Tool Contract

## Propósito

Toda tool en AVI debe ser una capacidad controlada, auditable y validable.

No se permiten tools “libres”, llamadas sueltas ni ejecución por nombres mágicos sin contrato.

---

## Contrato mínimo por tool

Cada tool debe declarar:

- `tool_name`
- `description`
- `input_contract`
- `output_contract`
- `risk_level`
- `authorization_policy`
- `audit_contract`
- `failure_contract`

---
## `ToolExecutionRequest`

El sistema debe poder construir una solicitud canónica de ejecución de tool con al menos:

- `request_id`
- `tool_name`
- `invoked_by`
- `input_payload`
- `risk_level`
- `authorization_context`
- `metadata`

Semántica:

- identifica inequívocamente la ejecución solicitada;
- transporta el payload validado;
- enlaza la ejecución con el contexto de autorización y auditoría.

---

## `ToolExecutionResult`

Toda ejecución debe poder devolverse mediante un resultado canónico con al menos:

- `success: bool`
- `tool_name: str`
- `result: Any | None`
- `error_code: str | None`
- `error_message: str | None`
- `metadata: dict[str, Any]`

Semántica:

- expresa si la tool completó o falló;
- devuelve resultado o error estructurado;
- deja metadatos suficientes para auditoría, latencia y recuperación.

---


## Input contract

Debe definir:

- parámetros requeridos;
- parámetros opcionales;
- validaciones de tipo;
- validaciones semánticas;
- restricciones de alcance.

Ejemplos de restricciones:

- roots seguros permitidos;
- comandos allowlisted;
- modos sólo lectura;
- tamaños máximos;
- tiempo máximo de ejecución.

---

## Output contract

Toda tool debe devolver una estructura estable con al menos:

- `success: bool`
- `tool_name: str`
- `result: Any | None`
- `error_code: str | None`
- `error_message: str | None`
- `metadata: dict[str, Any]`

### Metadatos recomendados

- `latency_ms`
- `risk_level`
- `scope`
- `reversible`
- `affected_resources`
- `next_step`

---

## Failure contract

Toda tool debe fallar de manera estructurada.

Nunca debe:

- lanzar errores crípticos a la interfaz final;
- modificar estado parcialmente sin reportarlo;
- ocultar causa ni scope del fallo.

Debe reportar:

- causa probable;
- severidad;
- sugerencia de recuperación;
- si hubo efectos parciales;
- si existe reversión posible.

---

## Audit contract

Toda tool ejecutada debe registrar como mínimo:

- actor;
- intención;
- tool usada;
- recurso o scope;
- resultado;
- latencia;
- nivel de autorización aplicado.

---

## Authorization contract

Antes de ejecutar una tool, el sistema debe poder responder:

- ¿cuál es su riesgo?
- ¿qué nivel de autorización requiere?
- ¿requiere confirmación?
- ¿requiere aprobación humana?
- ¿es reversible?

---

## Ownership

### Dueños principales

- `assistant/tools/tool_registry.py`
- `assistant/tools/tool_executor.py`
- futuros modelos/contratos de `assistant/tools/`

### Integración requerida

- `assistant/authorization/*`
- `assistant/security/audit.py`
- `assistant/supervisor/*`

### Ubicaciones prohibidas para lógica central de tool

- adapters
- `run_avi_voice.py`
- UI
- cualquier capa de respuesta

---

## Reglas de evolución

Ninguna tool nueva entra si no cumple:

- contrato mínimo;
- clasificación de riesgo;
- validación de entrada;
- failure contract;
- auditoría;
- tests unitarios.

---

## Estado actual

El proyecto ya tiene `ToolRegistry` y `ToolExecutor`, pero Sprint 0 congela con este documento el estándar que toda tool nueva o refactorizada deberá respetar.
