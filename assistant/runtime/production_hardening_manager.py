from __future__ import annotations

from dataclasses import dataclass

from assistant.distributed.federated_skill_registry import FederatedSkillRegistry
from assistant.distributed.node_capability_map import NodeCapabilityMap
from assistant.distributed.state_reconciler import ReconciliationResult, StateReconciler
from assistant.persistence.json_store import JsonStore
from assistant.runtime.evolution_backpressure import BackpressureDecision, EvolutionBackpressure
from assistant.runtime.recovery_manager import RecoveryManager, RecoveryResult
from assistant.runtime.work_queue import WorkQueue


@dataclass(slots=True)
class ProductionHardeningResult:
    recovery: RecoveryResult
    reconciliation: ReconciliationResult
    backpressure: BackpressureDecision
    queue_size: int


class ProductionHardeningManager:
    """
    Coordinates production hardening checks and runtime recovery.
    """

    def __init__(
        self,
        *,
        store: JsonStore,
        capability_map: NodeCapabilityMap,
        federated_registry: FederatedSkillRegistry,
        work_queue: WorkQueue | None = None,
    ) -> None:
        self.recovery_manager = RecoveryManager(store)
        self.reconciler = StateReconciler()
        self.backpressure = EvolutionBackpressure()
        self.capability_map = capability_map
        self.federated_registry = federated_registry
        self.work_queue = work_queue or WorkQueue()

    def run_cycle(
        self,
        *,
        cpu_load: float,
        memory_pressure: float,
    ) -> ProductionHardeningResult:
        recovery = self.recovery_manager.recover()
        reconciliation = self.reconciler.reconcile(
            capability_map=self.capability_map,
            federated_registry=self.federated_registry,
        )
        backpressure = self.backpressure.decide(
            queue_depth=self.work_queue.size(),
            cpu_load=cpu_load,
            memory_pressure=memory_pressure,
        )

        return ProductionHardeningResult(
            recovery=recovery,
            reconciliation=reconciliation,
            backpressure=backpressure,
            queue_size=self.work_queue.size(),
        )
