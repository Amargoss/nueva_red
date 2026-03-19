from __future__ import annotations

from dataclasses import dataclass
import fnmatch
import json
from pathlib import Path


@dataclass
class ExecutionPolicy:
    tenant: str
    role: str
    permissions: list[str]
    allowed_skills: list[str]


class PolicyEngine:
    """Policy-as-code evaluator loaded from JSON policy file."""

    def __init__(self, policy_path: Path | None = None) -> None:
        self.policy_path = policy_path or Path(__file__).resolve().parents[1] / ".." / "policies.json"
        self._policy = self._load()

    def _load(self) -> dict:
        if not self.policy_path.exists():
            return {
                "tenants": {
                    "default": {
                        "roles": {
                            "admin": {
                                "permissions": ["*"],
                                "allowed_skills": ["*"],
                            },
                            "user": {
                                "permissions": ["network:read", "filesystem:read", "email:send"],
                                "allowed_skills": ["web_search", "email", "pdf_reader"],
                            },
                        }
                    }
                }
            }
        return json.loads(self.policy_path.read_text())

    def get_policy(self, tenant: str, role: str) -> ExecutionPolicy:
        tenant_cfg = self._policy.get("tenants", {}).get(tenant, self._policy.get("tenants", {}).get("default", {}))
        role_cfg = tenant_cfg.get("roles", {}).get(role) or tenant_cfg.get("roles", {}).get("user", {})
        return ExecutionPolicy(
            tenant=tenant,
            role=role,
            permissions=role_cfg.get("permissions", []),
            allowed_skills=role_cfg.get("allowed_skills", []),
        )

    def allows_permission(self, policy: ExecutionPolicy, permission: str) -> bool:
        return "*" in policy.permissions or any(fnmatch.fnmatch(permission, p) for p in policy.permissions)

    def allows_skill(self, policy: ExecutionPolicy, skill_name: str) -> bool:
        return "*" in policy.allowed_skills or any(fnmatch.fnmatch(skill_name, s) for s in policy.allowed_skills)
