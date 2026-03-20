from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from datetime import datetime, timezone

from assistant.memory.contracts import MemoryKind, MemoryRecord, new_memory_id
from assistant.persistence.json_store import JsonStore


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass
class ConversationTurn:
    speaker: str
    text: str
    timestamp: datetime


class ConversationMemory:
    def __init__(self, max_turns: int = 20, store: JsonStore | None = None) -> None:
        self.max_turns = max_turns
        self._turns: deque[ConversationTurn] = deque(maxlen=max_turns)
        self.store = store

    def add_turn(self, speaker: str, text: str, *, user_id: str = "default-user", session_id: str = "default-session") -> ConversationTurn:
        turn = ConversationTurn(
            speaker=speaker,
            text=text,
            timestamp=utc_now(),
        )
        self._turns.append(turn)
        if self.store is not None:
            record = MemoryRecord(
                memory_id=new_memory_id("conversation"),
                user_id=user_id,
                memory_kind=MemoryKind.CONVERSATION,
                content={
                    "speaker": speaker,
                    "text": text,
                    "session_id": session_id,
                },
                utility_score=0.4,
                recency_score=1.0,
                created_at=turn.timestamp.isoformat(),
                expires_at=None,
                tags=("conversation", speaker),
                source="conversation_memory",
            )
            self.store.upsert(record.memory_id, record.to_dict())
        return turn

    def recent_turns(self) -> list[ConversationTurn]:
        return list(self._turns)

    def clear(self) -> None:
        self._turns.clear()

    def persistent_snapshot(self) -> list[dict]:
        if self.store is None:
            return []
        return self.store.all()
