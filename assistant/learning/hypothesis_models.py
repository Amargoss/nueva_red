from __future__ import annotations

from dataclasses import dataclass, field
from time import time
from typing import Any


@dataclass(slots=True)
class Hypothesis:
    hypothesis_id: str
    question_id: str
    title: str
    claim: str
    expected_effect: str
    confidence: float
    test_strategy: str
    status: str = "proposed"
    metadata: dict[str, Any] = field(default_factory=dict)
    created_at: float = field(default_factory=time)
