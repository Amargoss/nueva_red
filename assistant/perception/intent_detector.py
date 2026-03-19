from __future__ import annotations
from dataclasses import dataclass


@dataclass
class IntentResult:
    intent: str
    entities: dict


class IntentDetector:
    """
    Interfaz simple para percepción.
    """

    def detect(self, text: str) -> IntentResult:
        raise NotImplementedError
