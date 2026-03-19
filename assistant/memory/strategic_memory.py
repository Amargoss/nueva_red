from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
import json
import math
import os
import sqlite3
import time


@dataclass
class StrategyRecord:
    query: str
    skill: str
    plan_steps: list[str]
    estimated_cost: float
    success_probability: float
    timestamp: float = field(default_factory=time.time)


class StrategicMemory:
    def __init__(self) -> None:
        self.database_url = os.getenv("MEMORY_DATABASE_URL", "sqlite:///assistant_memory.db")
        self._init_schema()

    def _init_schema(self) -> None:
        if self.database_url.startswith("sqlite:///"):
            path = self.database_url.removeprefix("sqlite:///")
            with sqlite3.connect(path) as conn:
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS strategic_memory (id INTEGER PRIMARY KEY AUTOINCREMENT, record TEXT NOT NULL)"
                )
                conn.commit()
            return
        if self.database_url.startswith("postgres://") or self.database_url.startswith("postgresql://"):
            try:
                import psycopg  # type: ignore
            except Exception as exc:  # pragma: no cover
                raise RuntimeError("PostgreSQL backend requires psycopg package") from exc
            with psycopg.connect(self.database_url) as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        "CREATE TABLE IF NOT EXISTS strategic_memory (id SERIAL PRIMARY KEY, record JSONB NOT NULL)"
                    )
                    conn.commit()
            return
        raise ValueError(f"Unsupported MEMORY_DATABASE_URL: {self.database_url}")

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

    def save_strategy(self, strategy: dict) -> None:
        rec = StrategyRecord(
            query=strategy.get("query", ""),
            skill=strategy.get("skill", ""),
            plan_steps=strategy.get("plan_steps", []),
            estimated_cost=float(strategy.get("estimated_cost", 0)),
            success_probability=float(strategy.get("success_probability", 0)),
        )
        payload = json.dumps(rec.__dict__, default=str)
        if self.database_url.startswith("sqlite:///"):
            path = self.database_url.removeprefix("sqlite:///")
            with sqlite3.connect(path) as conn:
                conn.execute("INSERT INTO strategic_memory (record) VALUES (?)", (payload,))
                conn.commit()
            return

        import psycopg  # type: ignore
        with psycopg.connect(self.database_url) as conn:
            with conn.cursor() as cur:
                cur.execute("INSERT INTO strategic_memory (record) VALUES (%s)", (payload,))
                conn.commit()

    def _all(self) -> list[dict]:
        if self.database_url.startswith("sqlite:///"):
            path = self.database_url.removeprefix("sqlite:///")
            with sqlite3.connect(path) as conn:
                rows = conn.execute("SELECT record FROM strategic_memory ORDER BY id ASC").fetchall()
            return [json.loads(r[0]) for r in rows]

        import psycopg  # type: ignore
        with psycopg.connect(self.database_url) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT record FROM strategic_memory ORDER BY id ASC")
                rows = cur.fetchall()
        return [r[0] if isinstance(r[0], dict) else json.loads(r[0]) for r in rows]

    def best_for(self, query: str) -> dict | None:
        records = self._all()
        if not records:
            return None
        qv = self._tokens(query)
        return max(records, key=lambda s: self._cosine(qv, self._tokens(s.get("query", ""))))

    def history(self, limit: int = 20) -> list[dict]:
        try:
            return self._all()[-limit:]
        except Exception:
            return []
