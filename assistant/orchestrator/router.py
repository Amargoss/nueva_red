from __future__ import annotations


class SkillRouter:
    def route(self, intent: str, confidence: float = 0.0) -> str:
        mapping = {
            "research": "web_search",
            "email": "email",
            "document": "pdf_reader",
        }
        if confidence < 0.1:
            return "web_search"
        return mapping.get(intent, "web_search")
