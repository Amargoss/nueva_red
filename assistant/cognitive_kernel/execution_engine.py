from __future__ import annotations

from typing import Any

from assistant.cognitive_kernel.contracts import KernelDecision, KernelResponse


class KernelExecutionEngine:
    """
    Executes kernel decisions.

    The supervisor decides.
    The execution engine executes.
    """

    def __init__(
        self,
        *,
        action_service: Any,
        reflection_engine: Any,
        tts_provider: Any,
    ) -> None:
        self.action_service = action_service
        self.reflection_engine = reflection_engine
        self.tts_provider = tts_provider

    def execute(self, decision: KernelDecision) -> KernelResponse:
        if decision.mode == "supervisor":
            response_text = str((decision.supervisor_payload or {}).get("response", ""))
            reviewed_response = self._review(response_text)
            audio_response = self.tts_provider.synthesize(reviewed_response)

            return KernelResponse(
                text=decision.input_text,
                intent="supervisor",
                plan=[],
                action_result=None,
                response_text=reviewed_response,
                audio_response=audio_response,
                source_mode="supervisor",
                metadata={"supervisor": True},
            )

        action_result = None
        if decision.target_device_id:
            action_result = self.action_service.handle_text(
                decision.input_text,
                decision.target_device_id,
            )

        response_text = self._build_response_text(
            text=decision.input_text,
            intent=decision.intent,
            plan_steps=decision.plan_steps,
            action_result=action_result,
        )
        reviewed_response = self._review(response_text)
        audio_response = self.tts_provider.synthesize(reviewed_response)

        return KernelResponse(
            text=decision.input_text,
            intent=decision.intent,
            plan=decision.plan_steps,
            action_result=action_result,
            response_text=reviewed_response,
            audio_response=audio_response,
            source_mode=decision.mode,
        )

    def _review(self, response_text: str) -> str:
        review_method = getattr(self.reflection_engine, "review", None)
        if callable(review_method):
            return str(review_method(response_text))
        return response_text

    def _build_response_text(
        self,
        *,
        text: str,
        intent: str | None,
        plan_steps: list[str],
        action_result: dict[str, Any] | None,
    ) -> str:
        if intent == "conversation" or (not plan_steps and action_result is None):
            return f"Te escuché decir: {text}"

        if action_result and action_result.get("success"):
            return f"Acción completada para la intención '{intent}'."

        if action_result and not action_result.get("success"):
            return f"No se pudo completar la acción para la intención '{intent}'."

        return f"Procesado: {text}"
