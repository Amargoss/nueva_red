from __future__ import annotations

from assistant.home.context_manager import HomeContextManager
from assistant.home.models import HomeEvent


class HomeEventRouter:
    def __init__(self, context_manager: HomeContextManager) -> None:
        self.context_manager = context_manager
        self._history: list[HomeEvent] = []

    @property
    def history(self) -> list[HomeEvent]:
        return list(self._history)

    def route(self, event: HomeEvent):
        self._history.append(event)
        return self.context_manager.apply_event(event)
