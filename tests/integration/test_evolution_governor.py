from assistant.governance.evolution_governor import EvolutionGovernor
from assistant.skills.marketplace.candidate_models import SkillCandidate, SkillVersion


def test_evolution_governor_allows_safe_local_deploy():
    governor = EvolutionGovernor()

    candidate = SkillCandidate(
        candidate_id="cand-1",
        name="summary_candidate",
        description="Candidate skill",
        source_hypothesis_id="h-1",
        source_genome_id="g-1",
        intended_problem="Repeated summary flow",
        expected_benefit="Optimization",
        implementation_kind="workflow_skill",
        tool_chain=["pdf_reader"],
        plan_steps=["search", "summarize"],
        heuristic_basis=["search_and_verify"],
    )

    version = SkillVersion(
        version_id="cand-1-v1",
        candidate_id="cand-1",
        version_number=1,
        state="experimental",
        fitness_score=0.8,
    )

    result = governor.evaluate(
        actor_role="maintainer",
        authorization_level="local_deploy",
        candidate=candidate,
        version=version,
        fitness_score=0.8,
        target_scope="local",
        target_node_count=1,
    )

    assert result.allowed_to_proceed is True
    assert result.guard_decision is not None
    assert result.guard_decision.allowed is True


def test_evolution_governor_requests_approval_for_distributed_low_fitness():
    governor = EvolutionGovernor()

    candidate = SkillCandidate(
        candidate_id="cand-2",
        name="distributed_candidate",
        description="Candidate skill",
        source_hypothesis_id="h-2",
        source_genome_id="g-2",
        intended_problem="Repeated distributed flow",
        expected_benefit="Optimization",
        implementation_kind="workflow_skill",
        tool_chain=["tool"],
        plan_steps=["step1", "step2"],
        heuristic_basis=["iterative_refinement"],
    )

    version = SkillVersion(
        version_id="cand-2-v1",
        candidate_id="cand-2",
        version_number=1,
        state="experimental",
        fitness_score=0.58,
    )

    result = governor.evaluate(
        actor_role="admin",
        authorization_level="distributed_deploy",
        candidate=candidate,
        version=version,
        fitness_score=0.58,
        target_scope="distributed",
        target_node_count=2,
    )

    assert result.allowed_to_proceed is False
    assert result.approval_request is not None
    assert result.approval_request.status == "pending"
