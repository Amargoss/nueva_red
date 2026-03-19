# Current Contracts Map

## PipelineService.handle_audio
Entrada:
- audio_chunk: bytes
- target_device_id: str | None

Salida:
- dict con:
  - text
  - intent
  - plan
  - action_result
  - response_text
  - audio_response
  - supervisor? (opcional)

## SupervisorKernel.process
Entrada:
- text: str
- user_id
- user_role
- session_id

Salida:
- dict tipo output_envelope

## ExperienceStore actual
Entrada:
- Experience

Salida:
- add()
- all()

## Goal
Estos contratos serán la base para introducir el shadow kernel sin romper compatibilidad.
