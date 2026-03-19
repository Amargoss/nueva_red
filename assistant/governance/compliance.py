from __future__ import annotations

import time


class DataRetentionManager:
    def __init__(self, retention_days: int = 30) -> None:
        self.retention_days = retention_days

    def should_retain(self, timestamp: float) -> bool:
        return (time.time() - timestamp) <= self.retention_days * 24 * 3600


class GDPRManager:
    def __init__(self) -> None:
        self._deleted_subjects: set[str] = set()

    def mark_deleted(self, subject_id: str) -> None:
        self._deleted_subjects.add(subject_id)

    def is_deleted(self, subject_id: str) -> bool:
        return subject_id in self._deleted_subjects


class DataClassifier:
    def classify(self, text: str) -> str:
        lowered = text.lower()
        if any(k in lowered for k in ["password", "ssn", "secret", "token"]):
            return "restricted"
        if any(k in lowered for k in ["email", "phone", "address"]):
            return "sensitive"
        return "internal"


class DLPPolicy:
    def allows_export(self, classification: str) -> bool:
        return classification in {"internal", "sensitive"}
