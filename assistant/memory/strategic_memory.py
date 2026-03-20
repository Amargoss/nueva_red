from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
import math

from assistant.memory.contracts import MemoryKind, MemoryRecord, new_memory_id
from assistant.persistence.sqlite_store import SQLiteStore


class StrategicMemory:
    def __init__(self, store: SQLiteStore | None = None) -> None:
        self.store = store or SQLiteStore("assistant_memory.db", "strategic_memory")

    def _tokens(self, text: str) -> Counter:
        return Counter(text.lower().split())

    def _cosine(self, a: Counter, b: Counter) -> float:
        if not a or not b:
            return 0.0
        dot = sum(a[k] * b[k] for k in set(a) & set(b))
        norm_a = math.sqrt(sum(v * v for v in a.values()))
        norm_b = math.sqrt(sum(v * v for v in b.values()))
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return dot / (norm_a * norm_b)

    def save_strategy(self, strategy: dict) -> MemoryRecord:
        query = strategy.get("query", "")
        record = MemoryRecord(
            memory_id=strategy.get("memory_id", new_memory_id("strategy")),
            user_id=str(strategy.get("user_id", "default-user")),
            memory_kind=MemoryKind.STRATEGIC,
            content={
                "query": query,
                "skill": strategy.get("skill", ""),
                "plan_steps": list(strategy.get("plan_steps", [])),
                "estimated_cost": float(strategy.get("estimated_cost", 0.0)),
                "success_probability": float(strategy.get("success_probability", 0.0)),
            },
            utility_score=float(strategy.get("utility_score", 0.8)),
            recency_score=float(strategy.get("recency_score", 1.0)),
            created_at=str(strategy.get("created_at", datetime.now(timezone.utc).isoformat())),
            expires_at=strategy.get("expires_at"),
            tags=tuple(strategy.get("tags", ["strategic", strategy.get("skill", "unknown")])),
            source=str(strategy.get("source", "strategic_memory")),
            metadata=dict(strategy.get("metadata", {})),
        )
        self.store.upsert(record.memory_id, record.to_dict())
        return record

    def _all(self) -> list[dict]:
        return self.store.all()

    def best_for(self, query: str) -> dict | None:
        records = self._all()
        if not records:
            return None
        qv = self._tokens(query)
        return max(records, key=lambda s: self._cosine(qv, self._tokens(s.get("content", {}).get("query", s.get("query", "")))))

    def history(self, limit: int = 20) -> list[dict]:
        try:
            return self._all()[-limit:]
        except Exception:
            return []
