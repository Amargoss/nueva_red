from __future__ import annotations

from dataclasses import dataclass, field
from time import time
from typing import Any, Callable

from assistant.telemetry.operations_hub import OperationsHub


@dataclass(slots=True)
class ScheduledEvolutionJob:
    job_id: str
    name: str
    interval_seconds: int
    callback: Callable[[], Any]
    enabled: bool = True
    last_run_at: float | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


class EvolutionScheduler:
    """
    In-process scheduler for runtime evolutionary loops.
    """

    def __init__(self, operations_hub: OperationsHub | None = None) -> None:
        self.operations_hub = operations_hub or OperationsHub()
        self._jobs: dict[str, ScheduledEvolutionJob] = {}

    def register_job(
        self,
        *,
        job_id: str,
        name: str,
        interval_seconds: int,
        callback: Callable[[], Any],
        metadata: dict[str, Any] | None = None,
    ) -> None:
        self._jobs[job_id] = ScheduledEvolutionJob(
            job_id=job_id,
            name=name,
            interval_seconds=interval_seconds,
            callback=callback,
            metadata=metadata or {},
        )

    def list_jobs(self) -> list[ScheduledEvolutionJob]:
        return list(self._jobs.values())

    def run_due_jobs(self, now: float | None = None) -> list[dict[str, Any]]:
        now = time() if now is None else now
        results: list[dict[str, Any]] = []

        for job in self._jobs.values():
            if not job.enabled:
                continue

            should_run = (
                job.last_run_at is None
                or (now - job.last_run_at) >= job.interval_seconds
            )

            if not should_run:
                continue

            result = job.callback()
            job.last_run_at = now

            payload = {
                "job_id": job.job_id,
                "name": job.name,
                "result": result,
            }
            self.operations_hub.emit("scheduled_evolution_job_run", payload)
            results.append(payload)

        return results
