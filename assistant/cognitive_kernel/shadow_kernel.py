from __future__ import annotations

from assistant.cognitive_kernel.contracts import ShadowObservation
from assistant.cognitive_kernel.errors import ShadowObservationError
from assistant.cognitive_kernel.kernel_context import KernelContext
from assistant.telemetry.observation_logger import ObservationLogger


class ShadowCognitiveKernel:
    """
    Shadow kernel that observes legacy pipeline executions without changing
    the execution path.

    It must never break the production flow.
    """

    def __init__(self, observation_logger: ObservationLogger | None = None) -> None:
        self.observation_logger = observation_logger or ObservationLogger()

    def observe(
        self,
        *,
        observation: ShadowObservation,
        context: KernelContext | None = None,
    ) -> None:
        try:
            payload = observation.to_dict()

            if context is not None:
                payload["kernel_context"] = {
                    "session_id": context.session_id,
                    "user_id": context.user_id,
                    "source": context.source,
                    "metadata": context.metadata,
                    "created_at": context.created_at,
                }

            self.observation_logger.log(payload)
        except Exception as exc:  # pragma: no cover
            raise ShadowObservationError(str(exc)) from exc
