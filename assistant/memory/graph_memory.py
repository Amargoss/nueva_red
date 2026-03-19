from __future__ import annotations

import os
import sqlite3


class GraphMemory:
    """Production graph memory with Neo4j support and SQLite fallback."""

    def __init__(self) -> None:
        self.neo4j_uri = os.getenv("NEO4J_URI")
        self.neo4j_user = os.getenv("NEO4J_USER")
        self.neo4j_password = os.getenv("NEO4J_PASSWORD")
        self.sqlite_url = os.getenv("GRAPH_DATABASE_URL", "sqlite:///assistant_graph.db")
        self._use_neo4j = bool(self.neo4j_uri and self.neo4j_user and self.neo4j_password)
        if self._use_neo4j:
            from neo4j import GraphDatabase  # type: ignore

            self._driver = GraphDatabase.driver(self.neo4j_uri, auth=(self.neo4j_user, self.neo4j_password))
        else:
            path = self.sqlite_url.removeprefix("sqlite:///")
            with sqlite3.connect(path) as conn:
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS graph_edges (id INTEGER PRIMARY KEY AUTOINCREMENT, source TEXT, relation TEXT, target TEXT)"
                )
                conn.commit()

    def add_relation(self, source: str, relation: str, target: str) -> None:
        if self._use_neo4j:
            with self._driver.session() as session:
                session.run(
                    "MERGE (s:Entity {name: $source}) MERGE (t:Entity {name: $target}) MERGE (s)-[r:REL {name: $relation}]->(t)",
                    source=source,
                    target=target,
                    relation=relation,
                )
            return

        path = self.sqlite_url.removeprefix("sqlite:///")
        with sqlite3.connect(path) as conn:
            conn.execute(
                "INSERT INTO graph_edges (source, relation, target) VALUES (?, ?, ?)",
                (source, relation, target),
            )
            conn.commit()

    def neighbors(self, source: str) -> list[tuple[str, str]]:
        if self._use_neo4j:
            with self._driver.session() as session:
                res = session.run(
                    "MATCH (s:Entity {name: $source})-[r:REL]->(t:Entity) RETURN r.name as relation, t.name as target",
                    source=source,
                )
                return [(r["relation"], r["target"]) for r in res]

        path = self.sqlite_url.removeprefix("sqlite:///")
        with sqlite3.connect(path) as conn:
            rows = conn.execute("SELECT relation, target FROM graph_edges WHERE source = ?", (source,)).fetchall()
        return [(r, t) for r, t in rows]
