# Critical Paths

## Rutas críticas que no deben romperse en Fase 1
- assistant/runtime/conversation_runtime.py
- assistant/core/pipeline_service.py
- tests/integration/test_audio_to_home_pipeline.py
- tests/unit/test_pipeline_service.py

## Criterio
Toda modificación en Fase 1 debe preservar exactamente el comportamiento legacy.
