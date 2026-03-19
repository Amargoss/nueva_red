from __future__ import annotations

from assistant.home.home_skill_bridge import HomeSkillBridge
from assistant.perception.intent_detector import IntentDetector
from assistant.planning.planner import Planner


class HomeActionService:
    """
    Orquesta una acción doméstica simple desde intención + plan.
    """

    def __init__(
        self,
        intent_detector: IntentDetector,
        planner: Planner,
        home_skill_bridge: HomeSkillBridge,
    ) -> None:
        self.intent_detector = intent_detector
        self.planner = planner
        self.home_skill_bridge = home_skill_bridge

    def handle_text(self, text: str, target_device_id: str) -> dict:
        intent_result = self.intent_detector.detect(text)
        plan = self.planner.plan(intent_result.intent, intent_result.entities)

        if "respond" in plan.steps:
            return self.home_skill_bridge.execute("turn_on", target_device_id)

        return {
            "success": False,
            "reason": "no_action_planned",
        }
