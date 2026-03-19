from __future__ import annotations

from assistant.world_model.causal_graph import CausalGraph
from assistant.world_model.state_model import EnvironmentState


class WorldModel:
    def __init__(self) -> None:
        self.state = EnvironmentState()
        self.graph = CausalGraph()
        self.graph.add_relation("web_search", "knowledge_updated")
        self.graph.add_relation("email", "stakeholder_notified")
        self.graph.add_relation("pdf_reader", "document_understood")

    def apply_action(self, action: str, payload: dict | None = None) -> dict:
        effects = self.graph.infer_effects(action)
        for effect in effects:
            self.state.variables[effect] = True
        if payload:
            self.state.variables.update(payload)
        return {"effects": effects, "state": dict(self.state.variables)}
