from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from assistant.distributed.auto_repair_reconciler import AutoRepairReconciler
from assistant.distributed.distributed_evolution_manager import DistributedEvolutionManager
from assistant.distributed.federated_skill_registry import FederatedSkillRegistry
from assistant.distributed.mqtt_heartbeat_monitor import MQTTHeartbeatMonitor
from assistant.distributed.node_capability_map import NodeCapabilityMap
from assistant.distributed.node_health import NodeHealthChecker
from assistant.distributed.persistent_federated_skill_registry import PersistentFederatedSkillRegistry
from assistant.distributed.persistent_node_capability_map import PersistentNodeCapabilityMap
from assistant.distributed.runtime_deployer import RuntimeNodeDeployer
from assistant.distributed.state_reconciler import StateReconciler
from assistant.governance.evolution_governor import EvolutionGovernor
from assistant.persistence.json_store import JsonStore
from assistant.persistence.sqlite_store import SQLiteStore
from assistant.runtime.control_plane import RuntimeControlPlane
from assistant.runtime.evolution_scheduler import EvolutionScheduler
from assistant.runtime.runtime_snapshot import RuntimeSnapshotManager
from assistant.telemetry.operations_hub import OperationsHub


@dataclass(slots=True)
class RuntimeStack:
    operations_hub: OperationsHub
    capability_map: object
    federated_registry: object
    distributed_manager: DistributedEvolutionManager
    runtime_deployer: RuntimeNodeDeployer
    control_plane: RuntimeControlPlane
    scheduler: EvolutionScheduler
    reconciler: StateReconciler | None
    auto_repair: AutoRepairReconciler | None
    snapshot_manager: RuntimeSnapshotManager | None
    heartbeat_monitor: MQTTHeartbeatMonitor | None
    node_health_checker: NodeHealthChecker | None
    persistent: bool


def build_runtime_stack(
    *,
    cognitive_kernel,
    persistent: bool = False,
    base_dir: str | Path = "var/runtime",
) -> RuntimeStack:
    operations_hub = OperationsHub()

    reconciler = None
    auto_repair = None
    snapshot_manager = None
    heartbeat_monitor = None
    node_health_checker = None

    if persistent:
        base_dir = Path(base_dir)
        base_dir.mkdir(parents=True, exist_ok=True)

        capability_store = SQLiteStore(base_dir / "avi_runtime.db", "capability_map")
        registry_store = SQLiteStore(base_dir / "avi_runtime.db", "federated_registry")
        snapshot_store = JsonStore(base_dir / "runtime_snapshots.json")

        capability_map = PersistentNodeCapabilityMap(capability_store)
        federated_registry = PersistentFederatedSkillRegistry(registry_store)
        reconciler = StateReconciler()
        auto_repair = AutoRepairReconciler(reconciler=reconciler)
        snapshot_manager = RuntimeSnapshotManager(snapshot_store)
        heartbeat_monitor = MQTTHeartbeatMonitor()
        node_health_checker = NodeHealthChecker()
    else:
        capability_map = NodeCapabilityMap()
        federated_registry = FederatedSkillRegistry()

    distributed_manager = DistributedEvolutionManager(
        capability_map=capability_map,
        federated_registry=federated_registry,
    )

    runtime_deployer = RuntimeNodeDeployer(
        capability_map=capability_map,
        federated_registry=federated_registry,
        heartbeat_monitor=heartbeat_monitor,
        node_health_checker=node_health_checker,
    )

    governor = EvolutionGovernor()

    control_plane = RuntimeControlPlane(
        cognitive_kernel=cognitive_kernel,
        evolution_governor=governor,
        distributed_evolution_manager=distributed_manager,
        operations_hub=operations_hub,
    )

    scheduler = EvolutionScheduler(operations_hub=operations_hub)

    return RuntimeStack(
        operations_hub=operations_hub,
        capability_map=capability_map,
        federated_registry=federated_registry,
        distributed_manager=distributed_manager,
        runtime_deployer=runtime_deployer,
        control_plane=control_plane,
        scheduler=scheduler,
        reconciler=reconciler,
        auto_repair=auto_repair,
        snapshot_manager=snapshot_manager,
        heartbeat_monitor=heartbeat_monitor,
        node_health_checker=node_health_checker,
        persistent=persistent,
    )
