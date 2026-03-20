from __future__ import annotations

from enum import Enum


class UserRole(str, Enum):
    GUEST = "guest"
    USER = "user"
    ADMIN = "admin"
    ADMIN_OWNER = "admin_owner"

    def can_manage_sensitive_operations(self) -> bool:
        return self in {UserRole.ADMIN, UserRole.ADMIN_OWNER}

    def can_grant_sensitive_approval(self) -> bool:
        return self == UserRole.ADMIN_OWNER
