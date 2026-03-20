from __future__ import annotations

from datetime import datetime, timezone


def utility_score(*, text: str, assistant_response: str, mission_risk: int = 1, tool_count: int = 0, success: bool = True) -> float:
    richness = min(len(text.strip()) / 120.0, 1.0)
    answer_weight = min(len(assistant_response.strip()) / 160.0, 1.0)
    risk_weight = min(max(mission_risk, 1) / 3.0, 1.0)
    tool_weight = min(tool_count / 3.0, 1.0)
    success_weight = 0.2 if success else -0.2
    score = 0.25 * richness + 0.25 * answer_weight + 0.25 * risk_weight + 0.25 * tool_weight + success_weight
    return max(0.0, min(score, 1.0))


def recency_score(*, created_at: datetime, now: datetime | None = None, half_life_hours: float = 24.0) -> float:
    now = now or datetime.now(timezone.utc)
    age_hours = max((now - created_at).total_seconds() / 3600.0, 0.0)
    if half_life_hours <= 0:
        return 0.0
    score = 0.5 ** (age_hours / half_life_hours)
    return max(0.0, min(score, 1.0))
