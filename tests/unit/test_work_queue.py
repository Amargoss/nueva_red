from assistant.runtime.work_queue import QueueJob, WorkQueue


def test_work_queue_pushes_and_pops_fifo():
    queue = WorkQueue()

    queue.push(QueueJob(job_id="1", job_type="rollout", payload={}))
    queue.push(QueueJob(job_id="2", job_type="evolution", payload={}))

    first = queue.pop()
    second = queue.pop()

    assert first is not None and first.job_id == "1"
    assert second is not None and second.job_id == "2"
    assert queue.size() == 0
