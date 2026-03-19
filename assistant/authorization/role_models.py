from __future__ import annotations

from enum import Enum


class UserRole(str, Enum):
    GUEST = "guest"
    USER = "user"
    ADMIN = "admin"
    ADMIN_OWNER = "admin_owner"
