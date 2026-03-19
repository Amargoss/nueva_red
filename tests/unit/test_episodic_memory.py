import os
import tempfile

from assistant.memory.episodic_memory import EpisodicMemory


def test_episodic_memory_roundtrip():
    with tempfile.TemporaryDirectory() as td:
        os.environ["MEMORY_DATABASE_URL"] = f"sqlite:///{td}/ep.db"
        mem = EpisodicMemory()
        mem.add_episode({"query": "q1"})
        rec = mem.recent(limit=1)
        assert rec[0]["query"] == "q1"
