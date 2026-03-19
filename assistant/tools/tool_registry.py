from __future__ import annotations

from typing import Callable, Dict


class ToolRegistry:
    """
    Central registry for all executable tools.
    """

    def __init__(self) -> None:
        self._tools: Dict[str, Callable] = {}

    def register(self, name: str, tool: Callable) -> None:
        if name in self._tools:
            raise ValueError(f"Tool already registered: {name}")

        self._tools[name] = tool

    def get(self, name: str) -> Callable:
        if name not in self._tools:
            raise KeyError(f"Tool not found: {name}")

        return self._tools[name]

    def list_tools(self) -> list[str]:
        return list(self._tools.keys())
