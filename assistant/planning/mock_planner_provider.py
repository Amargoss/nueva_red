from __future__ import annotations

from assistant.planning.planner import Plan, Planner


class MockPlanner(Planner):
    def plan(self, intent: str | None, entities: dict[str, object]) -> Plan:
        if intent == "home_control":
            return Plan(
                steps=["detect_intent", "dispatch_home_action"],
                intent=intent,
                entities=entities,
            )

        if intent == "supervisor":
            return Plan(
                steps=[],
                intent=intent,
                entities=entities,
            )

        if intent == "document":
            return Plan(
                steps=["search", "summarize"],
                intent=intent,
                entities=entities,
            )

        return Plan(
            steps=["respond"],
            intent=intent,
            entities=entities,
        )
