from __future__ import annotations

from dataclasses import dataclass, field
from threading import RLock
from time import time
from typing import Any


@dataclass(slots=True)
class ApprovalRequest:
    request_id: str
    candidate_id: str
    requested_change: str
    requested_by: str
    target_scope: str
    reason: str
    status: str = "pending"
    metadata: dict[str, Any] = field(default_factory=dict)
    created_at: float = field(default_factory=time)


class ChangeApprovalStore:
    def __init__(self) -> None:
        self._items: list[ApprovalRequest] = []
        self._lock = RLock()

    def add(self, request: ApprovalRequest) -> None:
        with self._lock:
            self._items.append(request)

    def all(self) -> list[ApprovalRequest]:
        with self._lock:
            return list(self._items)

    def get(self, request_id: str) -> ApprovalRequest | None:
        with self._lock:
            for item in self._items:
                if item.request_id == request_id:
                    return item
            return None

    def set_status(self, request_id: str, status: str) -> bool:
        with self._lock:
            for item in self._items:
                if item.request_id == request_id:
                    item.status = status
                    return True
            return False


class ChangeApprovalManager:
    def __init__(self, store: ChangeApprovalStore | None = None) -> None:
        self.store = store or ChangeApprovalStore()

    def request_approval(
        self,
        *,
        candidate_id: str,
        requested_change: str,
        requested_by: str,
        target_scope: str,
        reason: str,
        metadata: dict[str, Any] | None = None,
    ) -> ApprovalRequest:
        request = ApprovalRequest(
            request_id=f"approval-{candidate_id}-{len(self.store.all()) + 1}",
            candidate_id=candidate_id,
            requested_change=requested_change,
            requested_by=requested_by,
            target_scope=target_scope,
            reason=reason,
            metadata=metadata or {},
        )
        self.store.add(request)
        return request

    def approve(self, request_id: str) -> bool:
        return self.store.set_status(request_id, "approved")

    def reject(self, request_id: str) -> bool:
        return self.store.set_status(request_id, "rejected")
