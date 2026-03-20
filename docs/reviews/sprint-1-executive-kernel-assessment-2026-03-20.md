# Sprint 1 — Executive Kernel assessment (2026-03-20)

## Veredicto corto

**Sprint 1 quedó muy cerca del cierre real, pero todavía no lo daría por 100% cerrado “a cabalidad”.**

Después del cierre reciente:

- `PipelineService` ya no conserva el camino legacy que competía con el Supervisor;
- `ToolExecutor` ya no tiene compat path fuera del gate oficial;
- `MemoryWriter` ya no escribe fuera de `MemoryGate`.

Eso resuelve el mayor bloqueo arquitectónico que tenía Sprint 1.

## Qué sí quedó cumplido

### 1. `ExecutionContext` ya es el contenedor oficial del ciclo ejecutivo

Se introdujeron tipos explícitos y campos ejecutivos para:

- clasificación de misión;
- policy de ejecución;
- requests/results de tools;
- decisión de memoria;
- flags explícitos (`memory_write_allowed`, `tool_execution_allowed`, `requires_confirmation`, `requires_approval`);
- auditoría estructurada.

### 2. El Supervisor ya orquesta una ruta ejecutiva real de extremo a extremo

`SupervisorKernel` ya ejecuta, en orden:

- normalización;
- clasificación;
- policy;
- autorización;
- planning;
- delegación;
- ejecución de agentes;
- reflection;
- tool gating / tool execution;
- memory gating;
- response assembly;
- output formatting.

### 3. `PipelineService` ya no compite como centro ejecutivo

Ahora `PipelineService` actúa como adapter de audio y sólo delega en:

1. `CognitiveKernel`, o
2. `SupervisorKernel`.

Si ninguno existe, falla explícitamente.

### 4. Tools y memory ya dependen del gate oficial

El enforcement quedó más limpio:

- las tools ya no pueden ejecutarse por compat path implícito;
- la escritura de memoria ya no ocurre fuera del gate explícito.

### 5. Ya existe evidencia de tests del núcleo supervisor y del cierre del pipeline legacy

La suite validada cubre:

- `tests/unit/supervisor`
- `tests/unit/test_pipeline_service.py`
- `tests/unit/test_pipeline_service_kernel_path.py`
- `tests/unit/test_pipeline_service_cognitive_kernel_path.py`
- `tests/integration/test_shadow_kernel_observation.py`
- `tests/integration/test_audio_to_home_pipeline.py`

## Qué impide decir que Sprint 1 está cerrado al 100%

### 1. La subordinación entre Supervisor y CognitiveKernel ya quedó fijada, pero debe reflejarse completamente en implementación

La arquitectura ya declara que `CognitiveKernel`/`KernelScheduler` es una capa subordinada al `SupervisorKernel`, no un segundo centro ejecutivo.

Eso resuelve la ambigüedad principal del sprint, pero todavía conviene seguir empujando la implementación para que no queden compat paths con semántica confusa.

### 2. La autorización sensible sigue siendo funcional, pero básica

Ya existe decisión explícita y flags, pero todavía no afirmaría que la política de acciones sensibles está endurecida al nivel final del roadmap.

### 3. Falta una validación más amplia fuera del paquete supervisor

La suite del supervisor y del pipeline ya pasa, pero Sprint 1 quedaría más sólidamente cerrado si además se verifican más rutas de integración con adapters y control plane superior sin caminos alternos ambiguos.

## Evaluación por criterio del sprint

## Objetivo arquitectónico

### “Hacer que `supervisor/` sea el sistema operativo ejecutivo real”

**Estado: arquitectónicamente cumplido; endurecimiento operativo todavía en curso.**

Razón:

- ya existe Executive Kernel real y dominante en la ruta principal;
- la relación exacta entre Supervisor y Cognitive Kernel ya quedó consolidada a nivel de arquitectura: supervisor soberano, cognitive worker subordinado;
- queda seguir cerrando compat paths para que la implementación refleje esa jerarquía sin ambigüedad.

## Resultado esperado

### Normalizar request

**Cumplido.**

### Clasificar misión

**Cumplido.**

### Resolver policy

**Cumplido.**

### Delegar tareas

**Cumplido.**

### Decidir uso de tools

**Cumplido.**

### Decidir autorización

**Cumplido de forma básica y explícita.**

### Decidir reflection

**Cumplido.**

### Decidir memoria

**Cumplido.**

### Ensamblar respuesta final

**Cumplido.**

## Trabajo técnico detallado

### 1. Convertir `ExecutionContext` en el contenedor oficial del ciclo de ejecución

**Cumplido.**

### 2. Separar normalización / clasificación / policy / delegación / ejecución / reflection / response assembly

**Cumplido.**

### 3. Formalizar decisiones como tipos y no dicts libres

**Cumplido en gran medida.**

### 4. Hacer que toda decisión agregue auditoría estructurada

**Cumplido en la ruta principal.**

### 5. Introducir flags explícitos

**Cumplido.**

### 6. Prohibir que el supervisor ejecute tools directamente sin contracts

**Cumplido.**

## Tests mínimos

### clasificación de misión

**Cubierto.**

### resolución de policy

**Cubierto.**

### delegación por tipo de misión

**Cubierto.**

### bloqueo/autorización de acciones sensibles

**Cubierto parcialmente, pero mejorado.**

### reflection activada/desactivada según policy

**Cubierto.**

### respuesta final armada desde resultados parciales

**Cubierto.**

## Dictamen final

### Mi respuesta directa

**La definición arquitectónica ya quedó cerrada; el cierre operativo total sigue muy cerca, pero aún depende de endurecer política y validaciones.**

### Mi evaluación realista

- **Implementación real conseguida:** sí.
- **Ruta principal del Executive Kernel:** sí.
- **Legacy path competitivo en `PipelineService`:** eliminado.
- **Compat paths de tools/memory:** eliminados.
- **Cierre total del sprint según su criterio arquitectónico:** muy cerca, pero aún no certificado al 100%.

### Qué falta para cerrarlo de verdad sin reservas

1. reflejar completamente en implementación la subordinación ya fijada entre `SupervisorKernel` y `CognitiveKernel`;
2. endurecer más la política de acciones sensibles en escenarios no triviales;
3. ampliar validaciones de integración para asegurar que no reaparece lógica ejecutiva fuera del supervisor en otros caminos.
