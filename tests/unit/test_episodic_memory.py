from datetime import datetime, timedelta, timezone

from assistant.memory.episodic_memory import EpisodicMemory
from assistant.persistence.sqlite_store import SQLiteStore


def test_episodic_memory_roundtrip(tmp_path):
    mem = EpisodicMemory(SQLiteStore(tmp_path / "ep.db", "episodic"))
    mem.add_episode({"query": "q1", "user_id": "u1"})
    rec = mem.recent(limit=1)
    assert rec[0]["content"]["query"] == "q1"


def test_episodic_memory_expiration(tmp_path):
    mem = EpisodicMemory(SQLiteStore(tmp_path / "ep.db", "episodic"))
    expired_at = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()
    mem.add_episode({"query": "old", "user_id": "u1", "expires_at": expired_at})

    expired = mem.expire(now=datetime.now(timezone.utc))

    assert len(expired) == 1
    assert mem.recent() == []


def test_episodic_memory_selective_delete(tmp_path):
    mem = EpisodicMemory(SQLiteStore(tmp_path / "ep.db", "episodic"))
    mem.add_episode({"query": "keep", "user_id": "u1", "tags": ["keep"]})
    mem.add_episode({"query": "delete", "user_id": "u1", "tags": ["delete-me"]})

    deleted = mem.delete_by_tag("delete-me")

    assert len(deleted) == 1
    remaining = mem.recent(limit=5)
    assert len(remaining) == 1
    assert remaining[0]["content"]["query"] == "keep"
