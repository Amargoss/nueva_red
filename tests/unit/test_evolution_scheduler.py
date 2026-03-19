from assistant.runtime.evolution_scheduler import EvolutionScheduler


def test_evolution_scheduler_runs_due_jobs():
    scheduler = EvolutionScheduler()

    calls = {"count": 0}

    def job():
        calls["count"] += 1
        return {"ok": True}

    scheduler.register_job(
        job_id="job-1",
        name="review-board",
        interval_seconds=60,
        callback=job,
    )

    first = scheduler.run_due_jobs(now=100.0)
    second = scheduler.run_due_jobs(now=120.0)
    third = scheduler.run_due_jobs(now=161.0)

    assert len(first) == 1
    assert len(second) == 0
    assert len(third) == 1
    assert calls["count"] == 2
