from __future__ import annotations


class ReflectionEngine:
    def reflect(self, query: str, result: dict) -> str:
        if "error" in str(result).lower():
            return f"Reflection: The execution for '{query}' failed partially; adjust skill selection and permissions."
        return f"Reflection: Query '{query}' completed successfully with actionable outputs."
