from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from threading import RLock
from typing import Any


class SQLiteStore:
    """
    Minimal SQLite-backed key-value/event store.
    """

    def __init__(self, db_path: str | Path, store_name: str) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.store_name = store_name
        self._lock = RLock()
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(str(self.db_path))
        connection.row_factory = sqlite3.Row
        return connection

    def _init_db(self) -> None:
        with self._lock:
            with self._connect() as conn:
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS records (
                        store_name TEXT NOT NULL,
                        record_id TEXT NOT NULL,
                        payload TEXT NOT NULL,
                        PRIMARY KEY (store_name, record_id)
                    )
                    """
                )
                conn.execute(
                    """
                    CREATE INDEX IF NOT EXISTS idx_records_store_name
                    ON records(store_name)
                    """
                )
                conn.commit()

    def upsert(self, record_id: str, payload: dict[str, Any]) -> None:
        with self._lock:
            with self._connect() as conn:
                conn.execute(
                    """
                    INSERT INTO records(store_name, record_id, payload)
                    VALUES (?, ?, ?)
                    ON CONFLICT(store_name, record_id)
                    DO UPDATE SET payload = excluded.payload
                    """,
                    (
                        self.store_name,
                        record_id,
                        json.dumps(payload, ensure_ascii=False),
                    ),
                )
                conn.commit()

    def get(self, record_id: str) -> dict[str, Any] | None:
        with self._lock:
            with self._connect() as conn:
                row = conn.execute(
                    """
                    SELECT payload
                    FROM records
                    WHERE store_name = ? AND record_id = ?
                    """,
                    (self.store_name, record_id),
                ).fetchone()

        if row is None:
            return None
        return json.loads(row["payload"])

    def all(self) -> list[dict[str, Any]]:
        with self._lock:
            with self._connect() as conn:
                rows = conn.execute(
                    """
                    SELECT payload
                    FROM records
                    WHERE store_name = ?
                    ORDER BY rowid
                    """,
                    (self.store_name,),
                ).fetchall()

        return [json.loads(row["payload"]) for row in rows]

    def delete(self, record_id: str) -> bool:
        with self._lock:
            with self._connect() as conn:
                cursor = conn.execute(
                    """
                    DELETE FROM records
                    WHERE store_name = ? AND record_id = ?
                    """,
                    (self.store_name, record_id),
                )
                conn.commit()
                return cursor.rowcount > 0

    def clear(self) -> None:
        with self._lock:
            with self._connect() as conn:
                conn.execute(
                    """
                    DELETE FROM records
                    WHERE store_name = ?
                    """,
                    (self.store_name,),
                )
                conn.commit()
