from fastapi import FastAPI
from fastapi.testclient import TestClient

from assistant.interface.admin_runtime_router import build_admin_runtime_router
from assistant.runtime.control_plane import RuntimeControlPlane
from assistant.runtime.evolution_scheduler import EvolutionScheduler
from assistant.telemetry.operations_hub import OperationsHub


class MockKernel:
    def process_text(self, *, text, target_device_id=None):
        return {
            "text": text,
            "intent": "conversation",
            "response_text": "ok",
            "source_mode": "planned",
        }


def test_admin_runtime_router_exposes_status_and_events():
    operations_hub = OperationsHub()
    control_plane = RuntimeControlPlane(
        cognitive_kernel=MockKernel(),
        operations_hub=operations_hub,
    )
    scheduler = EvolutionScheduler(operations_hub=operations_hub)

    scheduler.register_job(
        job_id="job-1",
        name="review-board",
        interval_seconds=60,
        callback=lambda: {"ok": True},
    )

    app = FastAPI()
    app.include_router(
        build_admin_runtime_router(
            control_plane=control_plane,
            scheduler=scheduler,
            operations_hub=operations_hub,
        )
    )

    client = TestClient(app)

    response = client.get("/admin/runtime/status")
    assert response.status_code == 200

    run_response = client.post("/admin/runtime/scheduler/run-due")
    assert run_response.status_code == 200

    events_response = client.get("/admin/runtime/events")
    assert events_response.status_code == 200
    assert isinstance(events_response.json(), list)
