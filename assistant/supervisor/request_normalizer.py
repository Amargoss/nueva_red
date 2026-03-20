from __future__ import annotations

import uuid
from typing import Any

from assistant.authorization.role_models import UserRole
from assistant.orchestration.execution_context import ExecutionContext, NormalizedRequest


class RequestNormalizer:
    """
    Converts raw user input into a NormalizedRequest.
    """

    def normalize(
        self,
        *,
        raw_text: str,
        user_id: str,
        user_role: UserRole,
        session_id: str,
        source: str = "text",
        metadata: dict[str, Any] | None = None,
        approval_granted: bool = False,
    ) -> ExecutionContext:

        cleaned = raw_text.strip()

        if not cleaned:
            raise ValueError("Input text cannot be empty.")

        request = NormalizedRequest(
            request_id=str(uuid.uuid4()),
            session_id=session_id,
            user_id=user_id,
            user_role=user_role,
            source=source,
            raw_text=raw_text,
            normalized_text=cleaned,
            metadata=metadata or {},
            approval_granted=approval_granted,
        )

        context = ExecutionContext(request=request)
        context.add_audit("request.normalized", source=source)

        return context
