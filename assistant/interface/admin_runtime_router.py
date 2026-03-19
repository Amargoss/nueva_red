from __future__ import annotations

from fastapi import APIRouter


def build_admin_runtime_router(
    *,
    control_plane,
    scheduler,
    operations_hub,
) -> APIRouter:
    router = APIRouter(prefix="/admin/runtime", tags=["admin-runtime"])

    @router.get("/status")
    def runtime_status():
        return {
            "control_plane": control_plane.status(),
            "scheduler_jobs": [
                {
                    "job_id": job.job_id,
                    "name": job.name,
                    "interval_seconds": job.interval_seconds,
                    "enabled": job.enabled,
                    "last_run_at": job.last_run_at,
                }
                for job in scheduler.list_jobs()
            ],
            "operations_summary": operations_hub.summary(),
        }

    @router.get("/events")
    def runtime_events():
        return [
            {
                "event_type": event.event_type,
                "payload": event.payload,
                "created_at": event.created_at,
            }
            for event in operations_hub.all()
        ]

    @router.post("/scheduler/run-due")
    def run_due_jobs():
        return scheduler.run_due_jobs()

    return router
