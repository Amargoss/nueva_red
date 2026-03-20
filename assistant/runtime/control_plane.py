from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from assistant.telemetry.operations_hub import OperationsHub


@dataclass(slots=True)
class RuntimeDeploymentDecision:
    allowed: bool
    reason: str
    metadata: dict[str, Any]


class RuntimeControlPlane:
    """
    Real runtime control plane.

    Responsibilities:
    - route live requests into the supervisor-governed cognitive kernel path
    - govern distributed deployment decisions
    - emit operational telemetry
    """

    def __init__(
        self,
        *,
        cognitive_kernel: Any,
        evolution_governor: Any | None = None,
        distributed_evolution_manager: Any | None = None,
        operations_hub: OperationsHub | None = None,
    ) -> None:
        self.cognitive_kernel = cognitive_kernel
        self.evolution_governor = evolution_governor
        self.distributed_evolution_manager = distributed_evolution_manager
        self.operations_hub = operations_hub or OperationsHub()

    def process_runtime_text(
        self,
        *,
        text: str,
        target_device_id: str | None = None,
    ) -> dict[str, Any]:
        result = self.cognitive_kernel.process_text(
            text=text,
            target_device_id=target_device_id,
        )
        self.operations_hub.emit(
            "runtime_text_processed",
            {
                "text": text,
                "target_device_id": target_device_id,
                "intent": result.get("intent"),
                "source_mode": result.get("source_mode"),
            },
        )
        return result

    def evaluate_distributed_deployment(
        self,
        *,
        actor_role: str,
        authorization_level: str,
        candidate: Any,
        version: Any,
        fitness_score: float,
        target_scope: str,
        target_node_ids: list[str],
    ) -> RuntimeDeploymentDecision:
        if self.evolution_governor is None:
            decision = RuntimeDeploymentDecision(
                allowed=False,
                reason="No hay evolution governor configurado.",
                metadata={},
            )
            self.operations_hub.emit("deployment_evaluation_failed", {"reason": decision.reason})
            return decision

        governor_result = self.evolution_governor.evaluate(
            actor_role=actor_role,
            authorization_level=authorization_level,
            candidate=candidate,
            version=version,
            fitness_score=fitness_score,
            target_scope=target_scope,
            target_node_count=len(target_node_ids),
        )

        payload = {
            "candidate_id": candidate.candidate_id,
            "target_scope": target_scope,
            "target_node_count": len(target_node_ids),
            "allowed_to_proceed": governor_result.allowed_to_proceed,
        }

        if governor_result.approval_request is not None:
            payload["approval_request_id"] = governor_result.approval_request.request_id

        self.operations_hub.emit("deployment_governor_evaluated", payload)

        return RuntimeDeploymentDecision(
            allowed=governor_result.allowed_to_proceed,
            reason=(
                governor_result.guard_decision.reason
                if governor_result.guard_decision is not None
                else governor_result.policy_decision.reason
            ),
            metadata=payload,
        )

    def deploy_distributed_candidate(
        self,
        *,
        candidate: Any,
        version: Any,
        target_node_ids: list[str],
        node_evaluations: list[Any],
    ) -> dict[str, Any]:
        if self.distributed_evolution_manager is None:
            result = {
                "success": False,
                "reason": "No hay distributed evolution manager configurado.",
            }
            self.operations_hub.emit("distributed_deployment_failed", result)
            return result

        distributed_result = self.distributed_evolution_manager.evolve_distributed(
            candidate=candidate,
            version=version,
            target_node_ids=target_node_ids,
            node_evaluations=node_evaluations,
        )

        payload = {
            "candidate_id": candidate.candidate_id,
            "rollout_id": distributed_result.rollout_plan.rollout_id,
            "collective_verdict": distributed_result.collective_evaluation.verdict,
            "rollback_triggered": distributed_result.rollback_result is not None,
        }
        self.operations_hub.emit("distributed_deployment_executed", payload)

        return {
            "success": True,
            "rollout_id": distributed_result.rollout_plan.rollout_id,
            "collective_verdict": distributed_result.collective_evaluation.verdict,
            "rollback_triggered": distributed_result.rollback_result is not None,
        }

    def status(self) -> dict[str, Any]:
        return {
            "event_summary": self.operations_hub.summary(),
            "latest_event_type": (
                None if self.operations_hub.latest() is None else self.operations_hub.latest().event_type
            ),
        }
