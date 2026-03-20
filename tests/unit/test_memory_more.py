from assistant.memory.profile_memory import ProfileMemory
from assistant.memory.strategic_memory import StrategicMemory
from assistant.persistence.json_store import JsonStore
from assistant.persistence.sqlite_store import SQLiteStore
from assistant.memory.vector_memory import VectorMemory


def test_strategic_best_for_and_history(tmp_path):
    sm = StrategicMemory(SQLiteStore(tmp_path / "s.db", "strategic"))
    sm.save_strategy({"query": "email team", "skill": "email", "plan_steps": ["send"]})
    sm.save_strategy({"query": "search trends", "skill": "web_search", "plan_steps": ["find"]})
    best = sm.best_for("email update")
    assert best["content"]["skill"] == "email"
    assert len(sm.history()) == 2


def test_memory_separation_by_type(tmp_path):
    profile = ProfileMemory(JsonStore(tmp_path / "profile.json"))
    strategic = StrategicMemory(SQLiteStore(tmp_path / "memory.db", "strategic"))

    profile.save_preference(user_id="u1", key="language", value="es")
    strategic.save_strategy({"user_id": "u1", "query": "plan sprint", "skill": "planner", "plan_steps": ["draft"]})

    assert profile.get_preferences(user_id="u1")[0]["memory_kind"] == "profile"
    assert strategic.history()[0]["memory_kind"] == "strategic"


def test_vector_memory_multiple_queries(tmp_path):
    vm = VectorMemory()
    vm.add("security incident response", {"type": "runbook"})
    vm.add("project status email", {"type": "mail"})
    out = vm.query("incident", limit=2)
    assert len(out) >= 1
    assert "score" in out[0]
