# Supervisor Executive Core

## Propósito

Este documento congela la decisión arquitectónica central de AVI:

> El `Supervisor` es el sistema operativo ejecutivo del sistema.

No es un router de prompts, no es un adapter, no es una tool y no es una capa de UI.
Es el componente que gobierna la ejecución de extremo a extremo.

---

## Responsabilidad central

El `Supervisor` debe ser dueño de las siguientes decisiones:

1. normalización de la solicitud;
2. clasificación de misión;
3. resolución de política de ejecución;
4. autorización previa a acciones sensibles;
5. delegación a agentes;
6. habilitación o bloqueo de tools;
7. activación de planning y reflection;
8. decisión de escritura en memoria;
9. ensamblado de respuesta final;
10. trazabilidad/auditoría del ciclo completo.

---

## Regla ejecutiva de autoridad

La autoridad ejecutiva de AVI queda definida con una sola cabeza decisional:

- `SupervisorKernel` es el único centro ejecutivo con autoridad final.
- `CognitiveKernel` deja de interpretarse como un segundo centro del core ejecutivo.
- `CognitiveKernel` se clasifica como worker de ejecución/scheduling subordinado al `SupervisorKernel`.
- cualquier scheduling, planning derivado o ejecución interna iniciada por `CognitiveKernel` debe operar dentro de una policy ya resuelta por el supervisor o como compat path en retirada.
- ninguna decisión final de autorización, memoria, tools, reflection o respuesta puede vivir de forma soberana en `CognitiveKernel`.

Esta regla existe para evitar dos cerebros ejecutivos en paralelo.

---

## Mapa oficial de ownership por módulo

## 1. Executive Core

### `assistant/supervisor/`

Dueño de:

- `SupervisorKernel`
- `RequestNormalizer`
- `MissionClassifier`
- `ExecutionPolicyResolver`
- `AuthorizationGate`
- `TaskDelegator`
- `ReflectionGate`
- futuros `MemoryGate`, `ToolGate`, `VerificationGate`, `ResultAssembler`

### `assistant/orchestration/`

Dueño de:

- `ExecutionContext`
- tipos canónicos del ciclo ejecutivo
- envelopes estructurados compartidos entre supervisor, agentes y respuesta

### `assistant/response/`

Dueño de:

- ensamblado de respuesta final
- formato de salida
- envelope final para adapters y API

---

## 2. Workers cognitivos

### `assistant/agents/`

Dueño de:

- razonamiento especializado por dominio
- propuestas de ejecución
- resultados estructurados al supervisor

Regla:

- los agentes nunca deciden política final ni autorización final;
- los agentes proponen, el supervisor decide.

### `assistant/cognitive_kernel/`

Dueño de:

- scheduling operativo y compatibilidad de ejecución
- adaptación de decisiones hacia motores de ejecución internos
- observación/sombra y persistencia instrumental del ciclo ejecutado

Regla:

- `CognitiveKernel` es un worker subordinado al `SupervisorKernel`;
- puede ejecutar, secuenciar o degradar rutas, pero no reemplazar la autoridad final del supervisor;
- cualquier autonomía temporal existente se considera compatibilidad transitoria y debe converger hacia control explícito del supervisor.

### `assistant/planning/`

Dueño de:

- heurísticas
- meta-heurísticas
- estrategias de plan
- validadores de plan

Regla:

- planning es servicio del supervisor, no autoridad final.

### `assistant/reflection/`

Dueño de:

- crítica/verificación/reflexión reusable
- chequeos reutilizables por tipo de misión

Regla:

- reflection no ensambla respuesta final; devuelve juicio al supervisor.

---

## 3. Capabilities controladas

### `assistant/tools/`

Dueño de:

- registro de herramientas
- contratos de tools
- ejecución validada
- errores estructurados
- clasificación de riesgo de tool

Regla:

- una tool nunca decide por sí misma si puede ejecutarse;
- la decisión pasa por supervisor + authorization.

### `assistant/authorization/`

Dueño de:

- niveles de autorización
- decisión canónica de autorización
- reglas de aprobación
- clasificación de sensibilidad

### `assistant/security/`

Dueño de:

- auditoría inmutable
- policy enforcement de seguridad
- sandbox/políticas transversales

---

## 4. Memory plane

### `assistant/memory/`

Dueño de:

- modelos de memoria
- promoción/expiración/borrado
- segmentación por tipo de memoria
- persistencia lógica y decisiones de utilidad/recencia

Regla:

- los adapters no escriben memoria directamente;
- el supervisor decide si la memoria se escribe.

---

## 5. Adapters externos

### Adapters

Incluye:

- voz
- CLI
- API HTTP
- UI futura
- bridges de integraciones

Responsabilidad permitida:

- traducir entrada/salida
- transportar datos
- serializar/deserializar
- manejar streaming/protocolo

Responsabilidad prohibida:

- política
- autorización
- lógica central de tools
- memoria central
- clasificación ejecutiva

---

## Mapa de dependencias permitido

### Dependencias permitidas

- `interface/*` → `supervisor`, `response`, `orchestration`
- `supervisor/*` → `orchestration`, `authorization`, `response`, `agents`, `tools`, `memory`, `planning`, `reflection`, `cognitive_kernel`
- `cognitive_kernel/*` → contratos compartidos, `planning`, `learning` y servicios auxiliares de ejecución; nunca adapters ni policy soberana
- `agents/*` → contratos compartidos y servicios auxiliares, pero no adapters
- `tools/*` → `authorization`, `security`, contratos internos necesarios
- `memory/*` → `persistence`, contratos internos y utilidades
- `response/*` → `orchestration`

### Dependencias prohibidas

- `supervisor/*` dependiendo de adapters concretos
- `tools/*` dependiendo de UI o adapters
- `authorization/*` dependiendo de adapters
- `memory/*` dependiendo de CLI/voz/web
- lógica ejecutiva nueva en `run_avi_voice.py`, `interface/*` o `assistant/core/pipeline_service.py`
- `assistant/cognitive_kernel/*` actuando como autoridad final paralela al `SupervisorKernel`

---

## Estado actual y decisión de congelación

### Rutas a congelar conceptualmente como legacy

- `assistant/core/pipeline_service.py`
- cualquier lógica ejecutiva agregada en `assistant/interface/*`
- cualquier lógica de autorización que aparezca fuera de `assistant/authorization/*` o `assistant/supervisor/*`

### Significado de “congelar conceptualmente”

No significa eliminar hoy esas rutas.
Significa que:

- no deben recibir nueva lógica central;
- sólo pueden recibir refactors de salida o migración;
- el ownership nuevo se mueve hacia el núcleo ejecutivo.

---

## Criterio de cumplimiento

Se considera que esta decisión está siendo respetada cuando:

- cualquier cambio nuevo puede ubicarse inequívocamente en un dueño arquitectónico;
- ningún adapter contiene lógica ejecutiva central nueva;
- `CognitiveKernel` opera como worker subordinado y no como segundo centro ejecutivo;
- toda acción sensible pasa por supervisor + authorization + audit;
- el `ExecutionContext` es el punto compartido de intercambio entre etapas del sistema.
