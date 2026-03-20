from __future__ import annotations

from time import perf_counter
from typing import Any

from assistant.cognitive_kernel.contracts import ShadowObservation
from assistant.cognitive_kernel.kernel import CognitiveKernel
from assistant.cognitive_kernel.kernel_context import KernelContext
from assistant.cognitive_kernel.shadow_kernel import ShadowCognitiveKernel
from assistant.learning.experience_models import ExperienceRecord
from assistant.learning.experience_store import ExperienceStore
from assistant.supervisor.supervisor_kernel import SupervisorKernel


class PipelineService:
    """
    Audio adapter that delegates into the supervisor-owned execution architecture.

    Priority:
    1. CognitiveKernel as subordinate execution worker (if configured)
    2. SupervisorKernel direct path (if configured)
    3. Fail fast (legacy execution path removed)
    """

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
        started = perf_counter()

        result = self.handle_text(text, target_device_id=target_device_id)
        response_text = str(result.get("response_text") or result.get("response") or "")
        audio_response = result.get("audio_response") or self.tts.synthesize(response_text)
        result["audio_response"] = audio_response
        result.setdefault("text", text)

        latency_ms = round((perf_counter() - started) * 1000, 2)
        self._observe_shadow(
            text=result.get("text", text),
            intent=result.get("intent"),
            entities=result.get("entities", {}),
            plan_steps=result.get("plan", []),
            action_result=result.get("action_result"),
            response_text=response_text,
            target_device_id=target_device_id,
            latency_ms=latency_ms,
            success=True if result.get("action_result") is None else bool(result["action_result"].get("success", False)),
            source="pipeline",
        )
        return result

    def handle_text(self, text: str, *, target_device_id: str | None = None) -> dict[str, Any]:
        result = self._process_text(text=text, target_device_id=target_device_id)
        response_text = str(result.get("response_text") or result.get("response") or "")
        result.setdefault("response_text", response_text)
        result.setdefault("text", text)
        return result

    def _process_text(self, *, text: str, target_device_id: str | None) -> dict[str, Any]:
        if self.cognitive_kernel is not None:
            return self.cognitive_kernel.process_text(
                text=text,
                target_device_id=target_device_id,
            )

        if self.supervisor is not None:
            supervisor_result = self.supervisor.process(
                text,
                source="voice",
            )
            response_text = str(supervisor_result.get("response") or "")
            return {
                "text": text,
                "intent": "supervisor",
                "plan": [],
                "action_result": None,
                "response_text": response_text,
                "supervisor": True,
                "audit": supervisor_result.get("audit", []),
                "audit_entries": supervisor_result.get("audit_entries", []),
                "tool_results": supervisor_result.get("tool_results", []),
            }

        raise RuntimeError(
            "PipelineService requires either `cognitive_kernel` or `supervisor_kernel`; legacy execution path has been removed."
        )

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
