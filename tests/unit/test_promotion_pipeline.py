from assistant.skills.marketplace.candidate_models import SkillCandidate, SkillVersion
from assistant.skills.marketplace.promotion_pipeline import PromotionPipeline
from assistant.skills.marketplace.version_store import VersionStore


def test_promotion_pipeline_promotes_valid_transition():
    store = VersionStore()
    pipeline = PromotionPipeline(store)

    candidate = SkillCandidate(
        candidate_id="cand-1",
        name="candidate_skill",
        description="Skill candidate",
        source_hypothesis_id="h-1",
        source_genome_id="g-1",
        intended_problem="Repeated flow",
        expected_benefit="Optimization",
        implementation_kind="workflow_skill",
        tool_chain=["tool1"],
        plan_steps=["step1"],
        heuristic_basis=["iterative_refinement"],
    )

    result = pipeline.promote(candidate, "experimental")

    assert result.success is True
    assert candidate.status == "experimental"
    assert store.latest_for_candidate("cand-1") is not None


def test_promotion_pipeline_rejects_invalid_transition():
    store = VersionStore()
    pipeline = PromotionPipeline(store)

    candidate = SkillCandidate(
        candidate_id="cand-2",
        name="candidate_skill",
        description="Skill candidate",
        source_hypothesis_id="h-1",
        source_genome_id="g-1",
        intended_problem="Repeated flow",
        expected_benefit="Optimization",
        implementation_kind="workflow_skill",
        tool_chain=["tool1"],
        plan_steps=["step1"],
        heuristic_basis=["iterative_refinement"],
        status="candidate",
    )

    result = pipeline.promote(candidate, "stable")
    assert result.success is False
