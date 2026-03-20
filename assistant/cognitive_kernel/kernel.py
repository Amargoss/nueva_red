from __future__ import annotations

from time import perf_counter

from assistant.cognitive_kernel.contracts import KernelResponse, ShadowObservation
from assistant.cognitive_kernel.kernel_context import KernelContext
from assistant.cognitive_kernel.scheduler import KernelScheduler
from assistant.cognitive_kernel.execution_engine import KernelExecutionEngine
from assistant.cognitive_kernel.shadow_kernel import ShadowCognitiveKernel
from assistant.learning.experience_models import ExperienceRecord
from assistant.learning.experience_store import ExperienceStore


class CognitiveKernel:
    """
    Runtime cognitive worker used by the supervisor-owned execution path.

    It does not replace shadow observation.
    It executes scheduling/execution work under the supervisor-owned architecture
    and must not be treated as an alternative sovereign executive core.
    """

    def __init__(
        self,
        *,
        scheduler: KernelScheduler,
        execution_engine: KernelExecutionEngine,
        shadow_kernel: ShadowCognitiveKernel | None = None,
        experience_store: ExperienceStore | None = None,
    ) -> None:
        self.scheduler = scheduler
        self.execution_engine = execution_engine
        self.shadow_kernel = shadow_kernel
        self.experience_store = experience_store

    def process_text(
        self,
        *,
        text: str,
        target_device_id: str | None = None,
    ) -> dict:
        started = perf_counter()

        decision = self.scheduler.schedule(
            text=text,
            target_device_id=target_device_id,
        )

        response = self.execution_engine.execute(decision)

        latency_ms = round((perf_counter() - started) * 1000, 2)
        self._persist_observation(
            response=response,
            target_device_id=target_device_id,
            latency_ms=latency_ms,
        )

        return response.to_dict()

    def _persist_observation(
        self,
        *,
        response: KernelResponse,
        target_device_id: str | None,
        latency_ms: float,
    ) -> None:
        if self.shadow_kernel is None and self.experience_store is None:
            return

        success = True if response.action_result is None else bool(response.action_result.get("success", False))

        try:
            observation = ShadowObservation(
                input_text=response.text,
                intent=response.intent,
                entities={},
                plan_steps=response.plan,
                action_result=response.action_result,
                response_text=response.response_text,
                success=success,
                target_device_id=target_device_id,
                latency_ms=latency_ms,
                source="cognitive_kernel",
            )

            if self.shadow_kernel is not None:
                self.shadow_kernel.observe(
                    observation=observation,
                    context=KernelContext(
                        source="cognitive_kernel",
                        target_device_id=target_device_id,
                        metadata={"source_mode": response.source_mode},
                    ),
                )

            if self.experience_store is not None:
                record = ExperienceRecord(
                    record_id=f"kernel-exp-{int(observation.timestamp * 1000)}",
                    input_text=response.text,
                    intent=response.intent,
                    entities={},
                    plan_steps=response.plan,
                    action_result=response.action_result,
                    response_text=response.response_text,
                    success=success,
                    target_device_id=target_device_id,
                    latency_ms=latency_ms,
                    source="cognitive_kernel",
                )
                self.experience_store.add_record(record)
        except Exception:
            return
