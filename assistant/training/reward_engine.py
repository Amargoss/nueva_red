from __future__ import annotations

"""
Compatibility wrapper.
Do not add new training logic here.
The canonical implementation lives in assistant.learning.reward_engine.
"""

from assistant.learning.reward_engine import RewardBreakdown, RewardEngine

__all__ = ["RewardBreakdown", "RewardEngine"]
