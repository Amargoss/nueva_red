from __future__ import annotations

from assistant.orchestration.execution_context import (
    ExecutionContext,
    MissionClassification,
    MissionType,
)


class MissionClassifier:
    """
    Simple rule-based mission classifier.
    Later versions may use ML/LLM classifiers.
    """

    def classify(self, context: ExecutionContext) -> None:

        text = context.request.normalized_text.lower()

        if any(word in text for word in ["buscar", "investigar", "research"]):
            mission = MissionType.RESEARCH

        elif any(word in text for word in ["programa", "codigo", "code"]):
            mission = MissionType.CODING

        elif any(word in text for word in ["analiza", "análisis", "analyze"]):
            mission = MissionType.ANALYSIS

        elif any(word in text for word in ["recuerda", "memoria"]):
            mission = MissionType.MEMORY_QUERY

        else:
            mission = MissionType.CHAT

        classification = MissionClassification(
            mission_type=mission,
            confidence=0.8,
            entities={},
            risk_level=1,
        )

        context.classification = classification
        context.add_audit("mission.classified")
