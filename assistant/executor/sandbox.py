from __future__ import annotations

from resource import RLIMIT_AS, RLIMIT_CPU, setrlimit
from typing import Any, Callable
from urllib.parse import urlparse
import time

from assistant.security.permissions import PermissionManager
from assistant.security.policy_engine import ExecutionPolicy, PolicyEngine
from assistant.security.sandbox_policy import SandboxPolicy


class SkillSandbox:
    def __init__(self, permissions: PermissionManager, policy: SandboxPolicy, policy_engine: PolicyEngine | None = None) -> None:
        self.permissions = permissions
        self.policy = policy
        self.policy_engine = policy_engine or PolicyEngine()

    def _enforce_resources(self) -> None:
        # best-effort process limits
        try:
            setrlimit(RLIMIT_CPU, (self.policy.timeout_seconds, self.policy.timeout_seconds + 1))
            max_bytes = self.policy.max_memory_mb * 1024 * 1024
            setrlimit(RLIMIT_AS, (max_bytes, max_bytes))
        except Exception:
            # Keep running in constrained environments where setrlimit is restricted.
            pass

    def _check_network_targets(self, kwargs: dict[str, Any]) -> None:
        for key, value in kwargs.items():
            if not isinstance(value, str):
                continue
            if key.endswith("url") or value.startswith("http"):
                domain = urlparse(value).netloc or value
                if not self.policy.is_api_allowed(f"https://{domain}"):
                    raise PermissionError(f"Network egress blocked for domain: {domain}")

    def run(
        self,
        func: Callable[..., Any],
        required_permissions: list[str],
        execution_policy: ExecutionPolicy,
        skill_name: str,
        **kwargs: Any,
    ) -> Any:
        if not self.policy_engine.allows_skill(execution_policy, skill_name):
            raise PermissionError(f"Skill '{skill_name}' not allowed by policy")

        for permission in required_permissions:
            if not self.policy_engine.allows_permission(execution_policy, permission):
                raise PermissionError(f"Permission '{permission}' denied by policy")

        if not self.permissions.validate(required_permissions):
            raise PermissionError(f"Missing runtime permissions: {required_permissions}")

        self._check_network_targets(kwargs)
        self._enforce_resources()

        start = time.time()
        result = func(**kwargs)
        elapsed = time.time() - start
        if elapsed > self.policy.timeout_seconds:
            raise TimeoutError("Skill execution exceeded sandbox timeout")
        return result
