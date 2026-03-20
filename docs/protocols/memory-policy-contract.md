# Memory Policy Contract

## Propósito

La memoria en AVI no es almacenamiento indiscriminado.
Es una capacidad gobernada por política, utilidad y contexto.

Este contrato define cómo debe decidirse la escritura, promoción y borrado de memoria.

---

## Tipos de memoria mínimos

AVI debe distinguir al menos:

- memoria conversacional;
- memoria episódica;
- memoria persistente/perfil;
- memoria estratégica/operativa.

---

## Decisión canónica: `MemoryWriteDecision`

Toda escritura relevante debe pasar por una decisión explícita.

Campos mínimos:

- `scope`
- `should_persist: bool`
- `records: list[dict[str, Any]]`

Campos recomendados para convergencia futura:

- `reason: str`
- `utility_score: float`
- `recency_score: float`
- `expiration_policy: str | None`
- `contains_sensitive_data: bool`
- `requires_redaction: bool`

---

## Reglas de política

### Regla 1

No todo turno se persiste.

### Regla 2

La memoria conversacional puede ser temporal y no promoverse automáticamente.

### Regla 3

Sólo debe persistirse información con valor claro para continuidad, preferencia o contexto operativo.

### Regla 4

La información sensible debe poder ser excluida, redactada o marcada para manejo especial.

### Regla 5

Debe existir borrado selectivo o expiración cuando corresponda.

---

## Dueño de la decisión

La decisión de memoria pertenece al núcleo ejecutivo:

- el supervisor decide si se intenta escribir;
- la capa memory implementa la persistencia y políticas concretas.

Los adapters no escriben memoria por su cuenta.

---

## Audit contract

Toda actualización significativa de memoria debe registrar:

- scope;
- si se persistió o no;
- razón;
- cantidad de records;
- sensibilidad si aplica.

---

## Failure contract

Si la memoria falla:

- el ciclo principal no debe colapsar por completo salvo caso crítico;
- el fallo debe quedar auditado;
- debe poder continuarse con memoria degradada si la policy lo permite.

---

## Estado actual

AVI ya posee `ConversationMemory`, `MemoryUpdateDecision` y stores persistentes parciales. Este documento congela el contrato objetivo para la evolución del memory plane en los próximos sprints.
