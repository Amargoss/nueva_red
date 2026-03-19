from __future__ import annotations

import time

from assistant.config.models import PlanStep
from assistant.executor.sandbox import SkillSandbox
from assistant.governance.authz import AccessContext
from assistant.marketplace.registry import SkillRegistry
from assistant.security.audit import ImmutableAuditLogger
from assistant.security.policy_engine import PolicyEngine


class SkillExecutor:
    def __init__(self, registry: SkillRegistry, sandbox: SkillSandbox) -> None:
        self.registry = registry
        self.sandbox = sandbox
        self.policy_engine = PolicyEngine()
        self.audit = ImmutableAuditLogger()

    def execute_step(self, step: PlanStep, access: AccessContext, request_id: str) -> dict:
        skill = self.registry.get_instance(step.skill_name)
        descriptor = self.registry.get_descriptor(step.skill_name)
        policy = self.policy_engine.get_policy(access.tenant_id, access.roles[0])

        started = time.perf_counter()
        try:
            output = self.sandbox.run(
                skill.run,
                descriptor.permissions,
                execution_policy=policy,
                skill_name=step.skill_name,
                **step.params,
            )
            latency_ms = (time.perf_counter() - started) * 1000
            self.registry.track_usage(step.skill_name, success=True, latency_ms=latency_ms)
            self.audit.log(
                request_id=request_id,
                tenant_id=access.tenant_id,
                actor=access.user_id,
                action=f"skill.execute.{step.skill_name}",
                status="success",
                details={"objective": step.objective, "latency_ms": round(latency_ms, 2)},
            )
            return {"step": step.action, "skill": step.skill_name, "output": output}
        except Exception as exc:
            latency_ms = (time.perf_counter() - started) * 1000
            self.registry.track_usage(step.skill_name, success=False, latency_ms=latency_ms)
            self.audit.log(
                request_id=request_id,
                tenant_id=access.tenant_id,
                actor=access.user_id,
                action=f"skill.execute.{step.skill_name}",
                status="error",
                details={"objective": step.objective, "error": str(exc), "latency_ms": round(latency_ms, 2)},
            )
            raise
