from assistant.skills.marketplace.candidate_models import SkillVersion
from assistant.skills.marketplace.rollback_manager import RollbackManager
from assistant.skills.marketplace.version_store import VersionStore


def test_rollback_manager_rolls_back_to_previous_version():
    store = VersionStore()
    store.add(
        SkillVersion(
            version_id="ver-1",
            candidate_id="cand-1",
            version_number=1,
            state="stable",
        )
    )
    store.add(
        SkillVersion(
            version_id="ver-2",
            candidate_id="cand-1",
            version_number=2,
            state="active",
        )
    )

    manager = RollbackManager(store)
    result = manager.rollback("cand-1")

    assert result.success is True
    assert result.rolled_back_to == 1
