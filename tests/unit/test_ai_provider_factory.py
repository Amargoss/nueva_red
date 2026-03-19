from assistant.ai.providers import (
    create_intent_detector,
    create_planner,
    create_reflection_engine,
)


def test_ai_factories():
    assert create_intent_detector() is not None
    assert create_planner() is not None
    assert create_reflection_engine() is not None
