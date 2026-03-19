from __future__ import annotations

from dataclasses import dataclass

from assistant.skills.marketplace.candidate_models import SkillVersion
from assistant.skills.marketplace.version_store import VersionStore


@dataclass(slots=True)
class RollbackResult:
    candidate_id: str
    rolled_back_to: int | None
    success: bool
    message: str


class RollbackManager:
    """
    Handles safe rollback to previous versions.
    """

    def __init__(self, version_store: VersionStore) -> None:
        self.version_store = version_store

    def rollback(self, candidate_id: str) -> RollbackResult:
        versions = [item for item in self.version_store.all() if item.candidate_id == candidate_id]
        versions = sorted(versions, key=lambda item: item.version_number)

        if len(versions) < 2:
            return RollbackResult(
                candidate_id=candidate_id,
                rolled_back_to=None,
                success=False,
                message="No hay una versión anterior disponible para rollback.",
            )

        current = versions[-1]
        previous = versions[-2]

        current.state = "rolled_back"
        previous.state = "active"

        return RollbackResult(
            candidate_id=candidate_id,
            rolled_back_to=previous.version_number,
            success=True,
            message=f"Rollback ejecutado hacia la versión {previous.version_number}.",
        )
