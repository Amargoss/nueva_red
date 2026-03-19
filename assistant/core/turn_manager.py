from __future__ import annotations


class TurnManager:
    def __init__(self) -> None:
        self._active = False

    def start_turn(self) -> None:
        self._active = True

    def end_turn(self) -> None:
        self._active = False

    def is_active(self) -> bool:
        return self._active
