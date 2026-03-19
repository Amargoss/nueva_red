from assistant.config.ai_config import AIConfig

from assistant.perception.mock_intent_provider import MockIntentDetector
from assistant.planning.mock_planner_provider import MockPlanner
from assistant.reflection.mock_reflection_provider import MockReflectionEngine


def create_intent_detector():
    provider = AIConfig.perception_provider()

    if provider == "mock":
        return MockIntentDetector()

    raise ValueError(f"Unknown perception provider: {provider}")


def create_planner():
    provider = AIConfig.planner_provider()

    if provider == "mock":
        return MockPlanner()

    raise ValueError(f"Unknown planner provider: {provider}")


def create_reflection_engine():
    provider = AIConfig.reflection_provider()

    if provider == "mock":
        return MockReflectionEngine()

    raise ValueError(f"Unknown reflection provider: {provider}")
