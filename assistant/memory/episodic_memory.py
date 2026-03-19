from __future__ import annotations

import json
import os
import sqlite3
from typing import Any


class EpisodicMemory:
    """Persistent episodic memory with SQLite fallback and PostgreSQL support hook."""

    def __init__(self) -> None:
        self.database_url = os.getenv("MEMORY_DATABASE_URL", "sqlite:///assistant_memory.db")
        self._init_schema()

    def _init_schema(self) -> None:
        if self.database_url.startswith("sqlite:///"):
            path = self.database_url.removeprefix("sqlite:///")
            with sqlite3.connect(path) as conn:
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS episodic_memory (id INTEGER PRIMARY KEY AUTOINCREMENT, episode TEXT NOT NULL)"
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
                        "CREATE TABLE IF NOT EXISTS episodic_memory (id SERIAL PRIMARY KEY, episode JSONB NOT NULL)"
                    )
                    conn.commit()
            return
        raise ValueError(f"Unsupported MEMORY_DATABASE_URL: {self.database_url}")

    def add_episode(self, episode: dict[str, Any]) -> None:
        if self.database_url.startswith("sqlite:///"):
            path = self.database_url.removeprefix("sqlite:///")
            with sqlite3.connect(path) as conn:
                conn.execute("INSERT INTO episodic_memory (episode) VALUES (?)", (json.dumps(episode, default=str),))
                conn.commit()
            return
        import psycopg  # type: ignore

        with psycopg.connect(self.database_url) as conn:
            with conn.cursor() as cur:
                cur.execute("INSERT INTO episodic_memory (episode) VALUES (%s)", (json.dumps(episode, default=str),))
                conn.commit()

    def recent(self, limit: int = 5) -> list[dict]:
        if self.database_url.startswith("sqlite:///"):
            path = self.database_url.removeprefix("sqlite:///")
            with sqlite3.connect(path) as conn:
                rows = conn.execute(
                    "SELECT episode FROM episodic_memory ORDER BY id DESC LIMIT ?", (limit,)
                ).fetchall()
            return [json.loads(r[0]) for r in rows]

        import psycopg  # type: ignore

        with psycopg.connect(self.database_url) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT episode FROM episodic_memory ORDER BY id DESC LIMIT %s", (limit,))
                rows = cur.fetchall()
        return [r[0] if isinstance(r[0], dict) else json.loads(r[0]) for r in rows]
