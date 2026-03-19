from assistant.cognitive_kernel.contracts import KernelDecision
from assistant.cognitive_kernel.execution_engine import KernelExecutionEngine


class MockActionService:
    def handle_text(self, text, target_device_id):
        return {"success": True, "target_device_id": target_device_id}


class MockReflection:
    def review(self, text):
        return f"reviewed:{text}"


class MockTTS:
    def synthesize(self, text):
        return f"audio:{text}".encode("utf-8")


def test_execution_engine_executes_planned_route():
    engine = KernelExecutionEngine(
        action_service=MockActionService(),
        reflection_engine=MockReflection(),
        tts_provider=MockTTS(),
    )

    decision = KernelDecision(
        mode="planned",
        input_text="enciende la luz",
        intent="home_control",
        entities={},
        plan_steps=["detect_intent", "dispatch_home_action"],
        target_device_id="light-1",
    )

    response = engine.execute(decision)

    assert response.intent == "home_control"
    assert response.action_result is not None
    assert response.response_text.startswith("reviewed:")
    assert response.audio_response.startswith(b"audio:")
