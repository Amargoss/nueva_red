from __future__ import annotations

from dataclasses import dataclass, field
from time import time
from typing import Any

from assistant.skills.marketplace.candidate_models import SkillCandidate, SkillVersion


@dataclass(slots=True)
class RuntimeDeployResult:
    candidate_id: str
    version: str
    deployed_nodes: list[str]
    failed_nodes: list[str]
    skipped_nodes: list[str]
    success: bool
    metadata: dict[str, Any] = field(default_factory=dict)


class RuntimeNodeDeployer:
    """
    Real node-side deployment adapter over capability map + federated registry.
    Optionally filters rollout targets through heartbeat and health state.
    """

    def __init__(
        self,
        *,
        capability_map,
        federated_registry,
        heartbeat_monitor=None,
        node_health_checker=None,
    ) -> None:
        self.capability_map = capability_map
        self.federated_registry = federated_registry
        self.heartbeat_monitor = heartbeat_monitor
        self.node_health_checker = node_health_checker

    def _is_node_healthy(self, node_id: str) -> bool:
        if self.heartbeat_monitor is None or self.node_health_checker is None:
            return True

        heartbeat = self.heartbeat_monitor.latest(node_id)
        if heartbeat is None:
            return False

        payload = heartbeat.payload
        heartbeat_age_seconds = max(0.0, time() - heartbeat.received_at)

        from assistant.distributed.node_health import NodeHealth

        ok, _ = self.node_health_checker.evaluate(
            NodeHealth(
                node_id=node_id,
                heartbeat_age_seconds=heartbeat_age_seconds,
                cpu_load=float(payload.get("cpu", 1.0)),
                memory_pressure=float(payload.get("memory_pressure", 1.0)),
                online=bool(payload.get("online", False)),
            )
        )
        return ok

    def deploy(
        self,
        *,
        candidate: SkillCandidate,
        version: SkillVersion,
        target_node_ids: list[str],
        state: str = "runtime_deployed",
    ) -> RuntimeDeployResult:
        deployed_nodes: list[str] = []
        failed_nodes: list[str] = []
        skipped_nodes: list[str] = []
        version_label = f"v{version.version_number}"

        for node_id in target_node_ids:
            if not self._is_node_healthy(node_id):
                skipped_nodes.append(node_id)
                continue

            updated = self.capability_map.set_capability_version(
                node_id=node_id,
                capability_name=candidate.candidate_id,
                version=version_label,
            )
            if updated:
                deployed_nodes.append(node_id)
            else:
                failed_nodes.append(node_id)

        if deployed_nodes:
            self.federated_registry.upsert(
                candidate_id=candidate.candidate_id,
                version=version_label,
                nodes=deployed_nodes,
                state=state,
                metadata={
                    "candidate_name": candidate.name,
                    "skipped_nodes": skipped_nodes,
                },
            )

        return RuntimeDeployResult(
            candidate_id=candidate.candidate_id,
            version=version_label,
            deployed_nodes=deployed_nodes,
            failed_nodes=failed_nodes,
            skipped_nodes=skipped_nodes,
            success=len(failed_nodes) == 0,
            metadata={"state": state},
        )
