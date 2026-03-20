from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True, frozen=True)
class AgentStructuredResult:
    summary: str
    output_type: str
    evidence: list[str] = field(default_factory=list)
    artifacts: list[str] = field(default_factory=list)
    handoff: str | None = None
    metadata: dict[str, object] = field(default_factory=dict)
