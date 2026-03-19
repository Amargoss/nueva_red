from assistant.perception.mock_intent_provider import MockIntentDetector


def test_mock_intent_detector():
    detector = MockIntentDetector()

    result = detector.detect("hola")

    assert result.intent == "conversation"
