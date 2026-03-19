from __future__ import annotations

from abc import ABC, abstractmethod


class BaseSkill(ABC):
    @abstractmethod
    def run(self, **kwargs):
        raise NotImplementedError
