from assistant.runtime.control_plane import RuntimeControlPlane
from assistant.telemetry.operations_hub import OperationsHub


class MockKernel:
    def process_text(self, *, text, target_device_id=None):
        return {
            "text": text,
            "intent": "conversation",
            "response_text": "ok",
            "source_mode": "planned",
        }


class MockGovernor:
    def evaluate(
        self,
        *,
        actor_role,
        authorization_level,
        candidate,
        version,
        fitness_score,
        target_scope,
        target_node_count,
    ):
        class _Policy:
            reason = "ok"

        class _Guard:
            reason = "deployment permitido"
            allowed = True

        class _Result:
            policy_decision = _Policy()
            guard_decision = _Guard()
            approval_request = None
            allowed_to_proceed = True

        return _Result()


def test_runtime_control_plane_processes_runtime_text():
    hub = OperationsHub()
    plane = RuntimeControlPlane(
        cognitive_kernel=MockKernel(),
        operations_hub=hub,
    )

    result = plane.process_runtime_text(text="hola")

    assert result["intent"] == "conversation"
    assert hub.latest() is not None
    assert hub.latest().event_type == "runtime_text_processed"


def test_runtime_control_plane_evaluates_deployment():
    class Candidate:
        candidate_id = "cand-1"

    class Version:
        pass

    hub = OperationsHub()
    plane = RuntimeControlPlane(
        cognitive_kernel=MockKernel(),
        evolution_governor=MockGovernor(),
        operations_hub=hub,
    )

    decision = plane.evaluate_distributed_deployment(
        actor_role="admin",
        authorization_level="distributed_deploy",
        candidate=Candidate(),
        version=Version(),
        fitness_score=0.8,
        target_scope="distributed",
        target_node_ids=["node-1", "node-2"],
    )

    assert decision.allowed is True
    assert hub.latest() is not None
    assert hub.latest().event_type == "deployment_governor_evaluated"
