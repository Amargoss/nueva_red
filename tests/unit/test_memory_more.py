import os
import tempfile

from assistant.memory.strategic_memory import StrategicMemory
from assistant.memory.vector_memory import VectorMemory


def test_strategic_best_for_and_history():
    with tempfile.TemporaryDirectory() as td:
        os.environ["MEMORY_DATABASE_URL"] = f"sqlite:///{td}/s.db"
        sm = StrategicMemory()
        sm.save_strategy({"query": "email team", "skill": "email", "plan_steps": ["send"]})
        sm.save_strategy({"query": "search trends", "skill": "web_search", "plan_steps": ["find"]})
        best = sm.best_for("email update")
        assert best["skill"] == "email"
        assert len(sm.history()) == 2


def test_vector_memory_multiple_queries():
    with tempfile.TemporaryDirectory() as td:
        os.environ["VECTOR_DATABASE_URL"] = f"sqlite:///{td}/v.db"
        vm = VectorMemory()
        vm.add("security incident response", {"type": "runbook"})
        vm.add("project status email", {"type": "mail"})
        out = vm.query("incident", limit=2)
        assert len(out) >= 1
        assert "score" in out[0]
