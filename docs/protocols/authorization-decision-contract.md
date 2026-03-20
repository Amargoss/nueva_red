# AuthorizationDecision Contract

## Propósito

`AuthorizationDecision` es el contrato canónico para determinar si AVI puede ejecutar una acción sensible.

No debe haber autorizaciones implícitas ni decisiones escondidas dentro de adapters o tools ad hoc.

---

## Alcance

Este contrato aplica a:

- ejecución de tools sensibles;
- modificación de archivos;
- cambios de configuración;
- instalación de dependencias;
- creación o despliegue de skills;
- autoinyección o autoextensión;
- operaciones Linux locales con impacto real.

---

## Campos mínimos del contrato

Un `AuthorizationDecision` canónico debe contener, como mínimo:

- `allowed: bool`
- `status`
- `reason: str`
- `required_level`

### Campos recomendados para convergencia futura

- `risk_level: int | str`
- `requires_confirmation: bool`
- `requires_human_approval: bool`
- `approval_granted: bool`
- `reversible: bool`
- `scope: str`
- `audit_payload: dict[str, Any]`

---

## Semántica obligatoria

### `allowed`

Indica si la acción puede continuar en el estado actual.

### `status`

Debe distinguir al menos:

- permitido;
- requiere aprobación explícita;
- prohibido.

### `reason`

Siempre debe ser explicable para operadores o para la capa de respuesta.

### `required_level`

Debe mapear al sistema oficial de niveles de autorización.

---

## Reglas de decisión

### Regla 1

Toda acción con impacto de estado debe pasar por autorización.

### Regla 2

Si una operación es reversible o de bajo riesgo, puede bastar autorización de nivel bajo.

### Regla 3

Si una operación cambia archivos, configuración, capacidades o despliegue, debe elevar riesgo y evaluación.

### Regla 4

Si el sistema requiere aprobación humana, la decisión debe indicarlo explícitamente y bloquear continuación automática.

### Regla 5

La explicación debe quedar disponible para auditoría y respuesta al usuario.

---

## Failure contract

Si una decisión no puede calcularse correctamente:

- la acción debe bloquearse por defecto;
- debe emitirse razón explícita;
- debe registrarse auditoría de bloqueo.

---

## Audit contract

Toda evaluación de autorización debe dejar trazabilidad mínima con:

- actor;
- nivel requerido;
- scope;
- motivo;
- resultado;
- necesidad o no de aprobación;
- reversibilidad.

---

## Ownership

### Dueños principales

- `assistant/authorization/*`
- `assistant/supervisor/authorization_gate.py`

### No dueños

- adapters
- tools individuales
- UI
- scripts sueltos

---

## Estado actual

El código actual ya posee una base en `assistant/authorization/operation_guard.py` y la integra en el `ExecutionContext`, pero Sprint 0 congela aquí el contrato formal que deberán respetar los siguientes cambios.
