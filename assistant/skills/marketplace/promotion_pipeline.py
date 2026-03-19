from __future__ import annotations

from dataclasses import dataclass

from assistant.skills.marketplace.candidate_models import SkillCandidate, SkillVersion
from assistant.skills.marketplace.version_store import VersionStore


ALLOWED_TRANSITIONS = {
    "candidate": {"experimental"},
    "experimental": {"validated", "deprecated"},
    "validated": {"stable", "deprecated"},
    "stable": {"deprecated"},
    "deprecated": set(),
    "rolled_back": {"experimental", "deprecated"},
    "active": {"deprecated"},
}


@dataclass(slots=True)
class PromotionResult:
    candidate_id: str
    from_state: str
    to_state: str
    success: bool
    message: str


class PromotionPipeline:
    def __init__(self, version_store: VersionStore) -> None:
        self.version_store = version_store

    def promote(self, candidate: SkillCandidate, to_state: str, notes: list[str] | None = None) -> PromotionResult:
        latest = self.version_store.latest_for_candidate(candidate.candidate_id)
        from_state = latest.state if latest else candidate.status

        allowed = ALLOWED_TRANSITIONS.get(from_state, set())
        if to_state not in allowed:
            return PromotionResult(
                candidate_id=candidate.candidate_id,
                from_state=from_state,
                to_state=to_state,
                success=False,
                message=f"Transición inválida: {from_state} -> {to_state}",
            )

        version_number = self.version_store.next_version_number(candidate.candidate_id)
        new_version = SkillVersion(
            version_id=f"{candidate.candidate_id}-v{version_number}",
            candidate_id=candidate.candidate_id,
            version_number=version_number,
            state=to_state,
            notes=notes or [],
        )
        self.version_store.add(new_version)
        candidate.status = to_state

        return PromotionResult(
            candidate_id=candidate.candidate_id,
            from_state=from_state,
            to_state=to_state,
            success=True,
            message=f"Promoción exitosa: {from_state} -> {to_state}",
        )
