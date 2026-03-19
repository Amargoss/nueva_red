from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class AccessContext:
    user_id: str
    tenant_id: str
    roles: list[str] = field(default_factory=lambda: ["user"])
    attributes: dict[str, str] = field(default_factory=dict)


class AuthorizationService:
    """RBAC + ABAC checks."""

    def __init__(self) -> None:
        self.role_scopes = {
            "admin": {"*"},
            "user": {"assistant:query", "skill:execute:web_search", "skill:execute:email", "skill:execute:pdf_reader"},
            "viewer": {"assistant:query"},
        }

    def is_allowed(self, context: AccessContext, scope: str, resource_attrs: dict[str, str] | None = None) -> bool:
        # RBAC
        allowed = any("*" in self.role_scopes.get(role, set()) or scope in self.role_scopes.get(role, set()) for role in context.roles)
        if not allowed:
            return False
        # ABAC
        attrs = resource_attrs or {}
        tenant_constraint = attrs.get("tenant_id")
        if tenant_constraint and tenant_constraint != context.tenant_id:
            return False
        return True
