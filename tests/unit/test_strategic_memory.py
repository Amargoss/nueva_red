from assistant.memory.strategic_memory import StrategicMemory
from assistant.persistence.sqlite_store import SQLiteStore


def test_plan_history_persists(tmp_path):
    mem = StrategicMemory(SQLiteStore(tmp_path / "m.db", "strategic"))
    mem.save_strategy({"query": "email team", "skill": "email", "plan_steps": ["send"]})
    hist = mem.history()
    assert len(hist) == 1
    assert hist[0]["content"]["skill"] == "email"
