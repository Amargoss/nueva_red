from __future__ import annotations

from dataclasses import dataclass


@dataclass
class PermissionContext:
    allowed_permissions: set[str]


class PermissionManager:
    def __init__(self, default_permissions: set[str] | None = None) -> None:
        self.context = PermissionContext(allowed_permissions=default_permissions or set())

    def validate(self, required_permissions: list[str]) -> bool:
        return set(required_permissions).issubset(self.context.allowed_permissions)

    def grant(self, permission: str) -> None:
        self.context.allowed_permissions.add(permission)
