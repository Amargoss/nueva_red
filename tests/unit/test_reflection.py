from assistant.reflection.mock_reflection_provider import MockReflectionEngine


def test_mock_reflection():
    engine = MockReflectionEngine()

    result = engine.review("hola")

    assert result == "hola"
