from __future__ import annotations

import json
from pathlib import Path
from threading import RLock
from typing import Any


class JsonStore:
    """
    Simple persistent JSON store for production hardening.
    """

    def __init__(self, file_path: str | Path) -> None:
        self.file_path = Path(file_path)
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = RLock()

    def load(self) -> list[dict[str, Any]]:
        with self._lock:
            if not self.file_path.exists():
                return []
            with self.file_path.open("r", encoding="utf-8") as handle:
                data = json.load(handle)
            if not isinstance(data, list):
                return []
            return data

    def save(self, items: list[dict[str, Any]]) -> None:
        with self._lock:
            temp_path = self.file_path.with_suffix(self.file_path.suffix + ".tmp")
            with temp_path.open("w", encoding="utf-8") as handle:
                json.dump(items, handle, ensure_ascii=False, indent=2)
            temp_path.replace(self.file_path)

    def append(self, item: dict[str, Any]) -> None:
        items = self.load()
        items.append(item)
        self.save(items)
