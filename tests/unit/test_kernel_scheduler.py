from assistant.cognitive_kernel.scheduler import KernelScheduler


class MockIntentDetector:
    def detect(self, text):
        return {"intent": "home_control", "entities": {"raw_text": text}}


class MockPlanner:
    def plan(self, intent, entities):
        class _Plan:
            steps = ["detect_intent", "dispatch_home_action"]
            metadata = {"planner": "mock"}
        return _Plan()


class MockSupervisor:
    def process(self, text):
        return {"response": f"supervisor:{text}"}


def test_scheduler_prefers_supervisor_when_it_answers():
    scheduler = KernelScheduler(
        supervisor_kernel=MockSupervisor(),
        intent_detector=MockIntentDetector(),
        planner=MockPlanner(),
    )

    decision = scheduler.schedule(text="hola", target_device_id=None)

    assert decision.mode == "supervisor"
    assert decision.intent == "supervisor"


def test_scheduler_uses_planner_when_supervisor_does_not_take_over():
    class EmptySupervisor:
        def process(self, text):
            return None

    scheduler = KernelScheduler(
        supervisor_kernel=EmptySupervisor(),
        intent_detector=MockIntentDetector(),
        planner=MockPlanner(),
    )

    decision = scheduler.schedule(text="enciende la luz", target_device_id="light-1")

    assert decision.mode == "planned"
    assert decision.intent == "home_control"
    assert "dispatch_home_action" in decision.plan_steps
