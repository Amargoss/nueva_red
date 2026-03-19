from assistant.skills.marketplace.candidate_models import SkillCandidate, SkillVersion


def test_skill_candidate_and_version_models_are_constructible():
    candidate = SkillCandidate(
        candidate_id="cand-1",
        name="document_summary_candidate",
        description="Candidate skill for repeated document summaries",
        source_hypothesis_id="h-1",
        source_genome_id="genome-r1",
        intended_problem="Repeated document summarization flow",
        expected_benefit="Reduce repeated manual steps",
        implementation_kind="workflow_skill",
        tool_chain=["pdf_reader", "summary_tool"],
        plan_steps=["search", "summarize"],
        heuristic_basis=["search_and_verify"],
    )

    version = SkillVersion(
        version_id="ver-1",
        candidate_id="cand-1",
        version_number=1,
        state="candidate",
    )

    assert candidate.name == "document_summary_candidate"
    assert version.version_number == 1
