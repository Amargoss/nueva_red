from assistant.skills.marketplace.candidate_models import SkillVersion
from assistant.skills.marketplace.version_store import VersionStore


def test_version_store_tracks_versions():
    store = VersionStore()

    store.add(
        SkillVersion(
            version_id="ver-1",
            candidate_id="cand-1",
            version_number=1,
            state="candidate",
        )
    )
    store.add(
        SkillVersion(
            version_id="ver-2",
            candidate_id="cand-1",
            version_number=2,
            state="experimental",
        )
    )

    latest = store.latest_for_candidate("cand-1")
    assert latest is not None
    assert latest.version_number == 2
    assert store.next_version_number("cand-1") == 3
