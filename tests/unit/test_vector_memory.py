import os
import tempfile

from assistant.memory.vector_memory import VectorMemory


def test_vector_memory_sqlite_roundtrip():
    with tempfile.TemporaryDirectory() as td:
        os.environ["VECTOR_DATABASE_URL"] = f"sqlite:///{td}/vectors.db"
        vm = VectorMemory()
        vm.add("alpha project roadmap", {"id": 1})
        vm.add("email product update", {"id": 2})
        out = vm.query("product email", limit=1)
        assert len(out) == 1
        assert "text" in out[0]
