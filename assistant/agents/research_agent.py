from __future__ import annotations


class ResearchAgent:
    def enrich(self, query: str) -> dict:
        return {"research_goal": query, "keywords": query.split()[:5]}
