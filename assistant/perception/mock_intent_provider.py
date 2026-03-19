from assistant.perception.intent_detector import IntentDetector, IntentResult


class MockIntentDetector(IntentDetector):

    def detect(self, text: str) -> IntentResult:
        return IntentResult(intent="conversation", entities={})
