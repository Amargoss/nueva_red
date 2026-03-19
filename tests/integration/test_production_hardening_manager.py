from pathlib import Path

from assistant.distributed.federated_skill_registry import FederatedSkillRegistry
from assistant.distributed.node_capability_map import NodeCapabilityMap
from assistant.persistence.json_store import JsonStore
from assistant.runtime.production_hardening_manager import ProductionHardeningManager
from assistant.runtime.work_queue import QueueJob, WorkQueue


def test_production_hardening_manager_runs_cycle(tmp_path: Path):
    store = JsonStore(tmp_path / "state.json")
    store.save([{"id": "persisted-1"}])

    capability_map = NodeCapabilityMap()
    capability_map.upsert(node_id="node-1", capabilities={"cand-1": "v1"})

    registry = FederatedSkillRegistry()
    registry.upsert(
        candidate_id="cand-1",
        version="v1",
        nodes=["node-1"],
        state="experimental",
    )

    queue = WorkQueue()
    queue.push(QueueJob(job_id="job-1", job_type="rollout", payload={}))

    manager = ProductionHardeningManager(
        store=store,
        capability_map=capability_map,
        federated_registry=registry,
        work_queue=queue,
    )

    result = manager.run_cycle(cpu_load=0.4, memory_pressure=0.4)

    assert result.recovery.success is True
    assert result.reconciliation.consistent is True
    assert result.backpressure.allowed is True
    assert result.queue_size == 1
