from __future__ import annotations

import math
import os
import sqlite3
from typing import Iterable


class VectorMemory:
    """Production vector memory using pgvector when configured, SQLite fallback for local dev."""

    def __init__(self) -> None:
        self.database_url = os.getenv("VECTOR_DATABASE_URL", os.getenv("MEMORY_DATABASE_URL", "sqlite:///assistant_memory.db"))
        self.vector_dim = int(os.getenv("VECTOR_DIM", "64"))
        self._init_schema()

    def _embed(self, text: str) -> list[float]:
        # deterministic embedding fallback; replace with model embedding in production
        vals = [0.0] * self.vector_dim
        for i, ch in enumerate(text.encode("utf-8")):
            vals[i % self.vector_dim] += (ch % 23) / 23.0
        norm = math.sqrt(sum(v * v for v in vals)) or 1.0
        return [v / norm for v in vals]

    def _to_csv(self, vec: Iterable[float]) -> str:
        return ",".join(f"{x:.8f}" for x in vec)

    def _from_csv(self, s: str) -> list[float]:
        return [float(x) for x in s.split(",") if x]

    def _init_schema(self) -> None:
        if self.database_url.startswith("sqlite:///"):
            path = self.database_url.removeprefix("sqlite:///")
            with sqlite3.connect(path) as conn:
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS vector_memory (id INTEGER PRIMARY KEY AUTOINCREMENT, text TEXT, embedding TEXT, metadata TEXT)"
                )
                conn.commit()
            return
        if self.database_url.startswith("postgres://") or self.database_url.startswith("postgresql://"):
            import psycopg  # type: ignore

            with psycopg.connect(self.database_url) as conn:
                with conn.cursor() as cur:
                    cur.execute("CREATE EXTENSION IF NOT EXISTS vector")
                    cur.execute(
                        f"CREATE TABLE IF NOT EXISTS vector_memory (id SERIAL PRIMARY KEY, text TEXT, embedding VECTOR({self.vector_dim}), metadata JSONB)"
                    )
                    conn.commit()
            return
        raise ValueError(f"Unsupported VECTOR_DATABASE_URL: {self.database_url}")

    def add(self, text: str, metadata: dict | None = None) -> None:
        emb = self._embed(text)
        metadata = metadata or {}
        if self.database_url.startswith("sqlite:///"):
            import json

            path = self.database_url.removeprefix("sqlite:///")
            with sqlite3.connect(path) as conn:
                conn.execute(
                    "INSERT INTO vector_memory (text, embedding, metadata) VALUES (?, ?, ?)",
                    (text, self._to_csv(emb), json.dumps(metadata)),
                )
                conn.commit()
            return

        import psycopg  # type: ignore
        with psycopg.connect(self.database_url) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO vector_memory (text, embedding, metadata) VALUES (%s, %s, %s)",
                    (text, emb, metadata),
                )
                conn.commit()

    def _cosine(self, a: list[float], b: list[float]) -> float:
        dot = sum(x * y for x, y in zip(a, b))
        na = math.sqrt(sum(x * x for x in a)) or 1.0
        nb = math.sqrt(sum(y * y for y in b)) or 1.0
        return dot / (na * nb)

    def query(self, text: str, limit: int = 3) -> list[dict]:
        q = self._embed(text)
        if self.database_url.startswith("sqlite:///"):
            import json

            path = self.database_url.removeprefix("sqlite:///")
            with sqlite3.connect(path) as conn:
                rows = conn.execute("SELECT text, embedding, metadata FROM vector_memory").fetchall()
            scored = []
            for t, emb, metadata in rows:
                score = self._cosine(q, self._from_csv(emb))
                scored.append((score, t, json.loads(metadata or "{}")))
            scored.sort(key=lambda x: x[0], reverse=True)
            return [{"text": t, "metadata": m, "score": s} for s, t, m in scored[:limit]]

        import psycopg  # type: ignore
        with psycopg.connect(self.database_url) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT text, metadata, 1 - (embedding <=> %s) AS score FROM vector_memory ORDER BY embedding <=> %s LIMIT %s",
                    (q, q, limit),
                )
                rows = cur.fetchall()
        return [{"text": t, "metadata": m or {}, "score": float(s)} for t, m, s in rows]
