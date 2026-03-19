from assistant.reflection.critic import ReflectionEngine


class MockReflectionEngine(ReflectionEngine):

    def review(self, response: str) -> str:
        return response
