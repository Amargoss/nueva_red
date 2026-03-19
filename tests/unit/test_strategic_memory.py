import os
import tempfile

from assistant.memory.strategic_memory import StrategicMemory


def test_plan_history_persists():
    with tempfile.TemporaryDirectory() as td:
        os.environ["MEMORY_DATABASE_URL"] = f"sqlite:///{td}/m.db"
        mem = StrategicMemory()
        mem.save_strategy({"query": "email team", "skill": "email", "plan_steps": ["send"]})
        hist = mem.history()
        assert len(hist) == 1
        assert hist[0]["skill"] == "email"
