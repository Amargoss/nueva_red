from __future__ import annotations

from typing import Any

from assistant.cognitive_kernel.contracts import KernelDecision
from assistant.planning.planner import LegacyPlanningAdapter, Planner


class KernelScheduler:
    """
    Scheduler for the subordinate cognitive worker layer.

    Priority:
    1. Respect a supervisor-owned route when it decides directly.
    2. Fall back to the official planner route otherwise.

    This scheduler is execution support, not an alternative executive authority.
    """

    def __init__(
        self,
        *,
        supervisor_kernel: Any | None = None,
        intent_detector: Any | None = None,
        planner: Planner | Any | None = None,
    ) -> None:
        self.supervisor_kernel = supervisor_kernel
        self.intent_detector = intent_detector
        self.planner = planner if isinstance(planner, Planner) else LegacyPlanningAdapter(planner) if planner else None

    def schedule(
        self,
        *,
        text: str,
        target_device_id: str | None = None,
    ) -> KernelDecision:
        if self.supervisor_kernel is not None:
            supervisor_result = self.supervisor_kernel.process(text)
            if supervisor_result and supervisor_result.get("response"):
                return KernelDecision(
                    mode="supervisor",
                    input_text=text,
                    intent="supervisor",
                    entities={},
                    plan_steps=[],
                    target_device_id=target_device_id,
                    supervisor_payload=supervisor_result,
                )

        if self.intent_detector is None or self.planner is None:
            return KernelDecision(
                mode="fallback",
                input_text=text,
                intent="conversation",
                entities={},
                plan_steps=["respond"],
                target_device_id=target_device_id,
            )

        detected = self.intent_detector.detect(text)
        if isinstance(detected, dict):
            intent = detected.get("intent")
            entities = detected.get("entities", {})
        else:
            intent = getattr(detected, "intent", None)
            entities = getattr(detected, "entities", {})

        if not intent and target_device_id:
            intent = "home_control"

        plan = self.planner.plan(intent, entities)

        return KernelDecision(
            mode="planned",
            input_text=text,
            intent=intent,
            entities=entities,
            plan_steps=plan.steps,
            target_device_id=target_device_id,
            metadata={"plan_metadata": plan.metadata},
        )
