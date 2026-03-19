import os
import tempfile

from assistant.memory.graph_memory import GraphMemory


def test_graph_memory_sqlite_neighbors():
    with tempfile.TemporaryDirectory() as td:
        os.environ.pop("NEO4J_URI", None)
        os.environ["GRAPH_DATABASE_URL"] = f"sqlite:///{td}/graph.db"
        gm = GraphMemory()
        gm.add_relation("a", "depends_on", "b")
        assert gm.neighbors("a") == [("depends_on", "b")]
