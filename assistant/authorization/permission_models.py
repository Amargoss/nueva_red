from __future__ import annotations

from enum import Enum, IntEnum


class AuthorizationLevel(IntEnum):
    LEVEL_1 = 1
    LEVEL_2 = 2
    LEVEL_3 = 3


class ApprovalPolicy(str, Enum):
    AUTO_APPROVE = "auto_approve"
    REQUIRE_OWNER_APPROVAL = "require_owner_approval"
    FORBIDDEN = "forbidden"
