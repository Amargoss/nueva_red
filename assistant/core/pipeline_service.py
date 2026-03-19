from __future__ import annotations

from time import perf_counter

from assistant.cognitive_kernel.contracts import ShadowObservation
from assistant.cognitive_kernel.kernel import CognitiveKernel
from assistant.cognitive_kernel.kernel_context import KernelContext
from assistant.cognitive_kernel.shadow_kernel import ShadowCognitiveKernel
from assistant.learning.experience_models import ExperienceRecord
from assistant.learning.experience_store import ExperienceStore
from assistant.supervisor.supervisor_kernel import SupervisorKernel


class PipelineService:

    def __init__(
        self,
        stt_provider,
        intent_detector,
        planner,
        action_service,
        reflection_engine,
        tts_provider,
        supervisor_kernel: SupervisorKernel | None = None,
        shadow_kernel: ShadowCognitiveKernel | None = None,
        experience_store: ExperienceStore | None = None,
        cognitive_kernel: CognitiveKernel | None = None,
    ):
        self.stt = stt_provider
        self.intent_detector = intent_detector
        self.planner = planner
        self.action_service = action_service
        self.reflection = reflection_engine
        self.tts = tts_provider
        self.supervisor = supervisor_kernel
        self.shadow_kernel = shadow_kernel
        self.experience_store = experience_store
        self.cognitive_kernel = cognitive_kernel

    def handle_audio(self, audio_chunk, target_device_id: str | None = None):
        text = self.stt.transcribe(audio_chunk)

        # Nuevo camino oficial: kernel real
        if self.cognitive_kernel is not None:
            return self.cognitive_kernel.process_text(
                text=text,
                target_device_id=target_device_id,
            )

        # Camino legacy preservado
        started = perf_counter()

        if self.supervisor:
            supervisor_result = self.supervisor.process(text)

            if supervisor_result and supervisor_result.get("response"):
                reviewed_response = supervisor_result["response"]
                audio_response = self.tts.synthesize(reviewed_response)

                elapsed_ms = round((perf_counter() - started) * 1000, 2)

                result = {
                    "text": text,
                    "intent": "supervisor",
                    "plan": [],
                    "action_result": None,
                    "response_text": reviewed_response,
                    "audio_response": audio_response,
                    "supervisor": True,
                }

                self._observe_shadow(
                    text=text,
                    intent="supervisor",
                    entities={},
                    plan_steps=[],
                    action_result=None,
                    response_text=reviewed_response,
                    target_device_id=target_device_id,
                    latency_ms=elapsed_ms,
                    success=True,
                    source="pipeline",
                )

                return result

        intent_result = self.intent_detector.detect(text)

        if isinstance(intent_result, dict):
            intent = intent_result.get("intent")
            entities = intent_result.get("entities", {})
        else:
            intent = getattr(intent_result, "intent", None)
            entities = getattr(intent_result, "entities", {})

        plan = self.planner.plan(intent, entities)
        plan_steps = getattr(plan, "steps", [])

        action_result = None
        if target_device_id:
            action_result = self.action_service.handle_text(
                text,
                target_device_id,
            )

        response_text = self._build_response_text(
            text=text,
            intent=intent,
            plan_steps=plan_steps,
            action_result=action_result,
        )

        reviewed_response = self._review(response_text)
        audio_response = self.tts.synthesize(reviewed_response)

        elapsed_ms = round((perf_counter() - started) * 1000, 2)
        success = True if action_result is None else bool(action_result.get("success", False))

        self._observe_shadow(
            text=text,
            intent=intent,
            entities=entities,
            plan_steps=plan_steps,
            action_result=action_result,
            response_text=reviewed_response,
            target_device_id=target_device_id,
            latency_ms=elapsed_ms,
            success=success,
            source="pipeline",
        )

        return {
            "text": text,
            "intent": intent,
            "plan": plan_steps,
            "action_result": action_result,
            "response_text": reviewed_response,
            "audio_response": audio_response,
        }

    def _review(self, response_text: str) -> str:
        review_method = getattr(self.reflection, "review", None)
        if callable(review_method):
            return str(review_method(response_text))
        return response_text

    def _observe_shadow(
        self,
        *,
        text: str,
        intent: str | None,
        entities: dict,
        plan_steps: list[str],
        action_result: dict | None,
        response_text: str,
        target_device_id: str | None,
        latency_ms: float,
        success: bool,
        source: str,
    ) -> None:
        if self.shadow_kernel is None and self.experience_store is None:
            return

        try:
            observation = ShadowObservation(
                input_text=text,
                intent=intent,
                entities=entities,
                plan_steps=plan_steps,
                action_result=action_result,
                response_text=response_text,
                success=success,
                target_device_id=target_device_id,
                latency_ms=latency_ms,
                source=source,
            )

            if self.shadow_kernel is not None:
                self.shadow_kernel.observe(
                    observation=observation,
                    context=KernelContext(
                        source=source,
                        target_device_id=target_device_id,
                        metadata={"target_device_id": target_device_id},
                    ),
                )

            if self.experience_store is not None:
                record = ExperienceRecord(
                    record_id=f"exp-{int(observation.timestamp * 1000)}",
                    input_text=text,
                    intent=intent,
                    entities=entities,
                    plan_steps=plan_steps,
                    action_result=action_result,
                    response_text=response_text,
                    success=success,
                    target_device_id=target_device_id,
                    latency_ms=latency_ms,
                    source=source,
                )
                self.experience_store.add_record(record)
        except Exception:
            return

    def _build_response_text(
        self,
        *,
        text: str,
        intent: str | None,
        plan_steps: list[str],
        action_result: dict | None,
    ) -> str:
        if intent == "conversation" or (not plan_steps and action_result is None):
            return f"Te escuché decir: {text}"

        if action_result and action_result.get("success"):
            return f"Acción completada para la intención '{intent}'."

        if action_result and not action_result.get("success"):
            return f"No se pudo completar la acción para la intención '{intent}'."

        return f"Procesado: {text}"
