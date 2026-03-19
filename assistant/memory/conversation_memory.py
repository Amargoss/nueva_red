from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from datetime import datetime, timezone


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass
class ConversationTurn:
    speaker: str
    text: str
    timestamp: datetime


class ConversationMemory:
    def __init__(self, max_turns: int = 20) -> None:
        self.max_turns = max_turns
        self._turns: deque[ConversationTurn] = deque(maxlen=max_turns)

    def add_turn(self, speaker: str, text: str) -> ConversationTurn:
        turn = ConversationTurn(
            speaker=speaker,
            text=text,
            timestamp=utc_now(),
        )
        self._turns.append(turn)
        return turn

    def recent_turns(self) -> list[ConversationTurn]:
        return list(self._turns)

    def clear(self) -> None:
        self._turns.clear()
