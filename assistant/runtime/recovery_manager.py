from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from assistant.persistence.json_store import JsonStore


@dataclass(slots=True)
class RecoveryResult:
    recovered_items: int
    success: bool
    message: str


class RecoveryManager:
    """
    Restores persisted operational state after restart.
    """

    def __init__(self, store: JsonStore) -> None:
        self.store = store

    def recover(self) -> RecoveryResult:
        items = self.store.load()
        return RecoveryResult(
            recovered_items=len(items),
            success=True,
            message=f"Se recuperaron {len(items)} elementos persistidos.",
        )

    def snapshot(self, items: list[dict[str, Any]]) -> None:
        self.store.save(items)
