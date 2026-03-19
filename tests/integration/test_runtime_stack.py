from assistant.runtime.runtime_stack import build_runtime_stack


class MockKernel:
    def process_text(self, *, text, target_device_id=None):
        return {
            "text": text,
            "intent": "conversation",
            "response_text": "ok",
            "source_mode": "planned",
        }


def test_runtime_stack_builds_operational_components():
    stack = build_runtime_stack(cognitive_kernel=MockKernel())

    assert stack.control_plane is not None
    assert stack.scheduler is not None
    assert stack.operations_hub is not None

    result = stack.control_plane.process_runtime_text(text="hola")
    assert result["intent"] == "conversation"
