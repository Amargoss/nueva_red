from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class OrchestratorState:
    history: list[dict] = field(default_factory=list)
    last_result: dict | None = None
