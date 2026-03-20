from __future__ import annotations

from dataclasses import dataclass, asdict
from hashlib import sha256
import json
import time
from pathlib import Path
from typing import Any


@dataclass
class AuditEvent:
    timestamp: float
    request_id: str
    tenant_id: str
    actor: str
    action: str
    status: str
    details: dict
    prev_hash: str

    def event_hash(self) -> str:
        payload = json.dumps(asdict(self), sort_keys=True, default=str)
        return sha256(payload.encode("utf-8")).hexdigest()


class ImmutableAuditLogger:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or Path("audit.log")
        self._last_hash = self._recover_last_hash()

    def _recover_last_hash(self) -> str:
        if not self.path.exists():
            return ""
        last = ""
        for line in self.path.read_text().splitlines():
            try:
                obj = json.loads(line)
                last = obj.get("hash", last)
            except json.JSONDecodeError:
                continue
        return last

    def log(self, request_id: str, tenant_id: str, actor: str, action: str, status: str, details: dict) -> str:
        event = AuditEvent(
            timestamp=time.time(),
            request_id=request_id,
            tenant_id=tenant_id,
            actor=actor,
            action=action,
            status=status,
            details=details,
            prev_hash=self._last_hash,
        )
        h = event.event_hash()
        record = asdict(event)
        record["hash"] = h
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
        self._last_hash = h
        return h

    def log_local_operation(
        self,
        *,
        request_id: str,
        actor: str,
        operation_name: str,
        status: str,
        details: dict[str, Any],
        tenant_id: str = "default",
    ) -> str:
        return self.log(
            request_id=request_id,
            tenant_id=tenant_id,
            actor=actor,
            action=f"local.{operation_name}",
            status=status,
            details=details,
        )

    def log_tool_execution(
        self,
        *,
        request_id: str,
        actor: str,
        tool_name: str,
        status: str,
        details: dict[str, Any],
        tenant_id: str = "default",
    ) -> str:
        return self.log(
            request_id=request_id,
            tenant_id=tenant_id,
            actor=actor,
            action=f"tool.{tool_name}",
            status=status,
            details=details,
        )


class InMemoryAuditLogger:
    def __init__(self) -> None:
        self.events: list[dict[str, Any]] = []

    def log_local_operation(
        self,
        *,
        request_id: str,
        actor: str,
        operation_name: str,
        status: str,
        details: dict[str, Any],
        tenant_id: str = "default",
    ) -> str:
        record = {
            "request_id": request_id,
            "tenant_id": tenant_id,
            "actor": actor,
            "action": f"local.{operation_name}",
            "status": status,
            "details": details,
        }
        self.events.append(record)
        return f"memory-audit-{len(self.events)}"

    def log_tool_execution(
        self,
        *,
        request_id: str,
        actor: str,
        tool_name: str,
        status: str,
        details: dict[str, Any],
        tenant_id: str = "default",
    ) -> str:
        record = {
            "request_id": request_id,
            "tenant_id": tenant_id,
            "actor": actor,
            "action": f"tool.{tool_name}",
            "status": status,
            "details": details,
        }
        self.events.append(record)
        return f"memory-audit-{len(self.events)}"
