from __future__ import annotations

import json
from pathlib import Path
from threading import RLock
from typing import Any


class EvolutionLog:
    """
    Thread-safe JSONL writer for cognitive evolution events.
    """

    def __init__(self, file_path: str | None = None) -> None:
        self.file_path = file_path
        self._events: list[dict[str, Any]] = []
        self._lock = RLock()

    def append(self, event: dict[str, Any]) -> None:
        with self._lock:
            self._events.append(event)

            if self.file_path:
                path = Path(self.file_path)
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("a", encoding="utf-8") as handle:
                    handle.write(json.dumps(event, ensure_ascii=False, default=str) + "\n")

    def all(self) -> list[dict[str, Any]]:
        with self._lock:
            return list(self._events)
