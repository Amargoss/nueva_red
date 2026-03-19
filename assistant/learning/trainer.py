from __future__ import annotations

from assistant.learning.reward_engine import RewardBreakdown


class Trainer:
    """
    Minimal trainer that aggregates reward history and emits learning guidance.
    """

    def summarize_rewards(self, rewards: list[RewardBreakdown]) -> dict[str, float]:
        if not rewards:
            return {
                "count": 0,
                "average_total_reward": 0.0,
            }

        avg_total = round(sum(item.total_reward for item in rewards) / len(rewards), 4)
        return {
            "count": float(len(rewards)),
            "average_total_reward": avg_total,
        }
