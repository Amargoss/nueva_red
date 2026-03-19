from assistant.distributed.node_capability_map import NodeCapabilityMap
from assistant.distributed.skill_rollout import DistributedSkillRollout
from assistant.skills.marketplace.candidate_models import SkillCandidate, SkillVersion


def test_distributed_skill_rollout_assigns_and_applies_versions():
    capability_map = NodeCapabilityMap()
    capability_map.upsert(node_id="node-1", capabilities={})
    capability_map.upsert(node_id="node-2", capabilities={})

    rollout = DistributedSkillRollout(capability_map)

    candidate = SkillCandidate(
        candidate_id="cand-1",
        name="summary_candidate",
        description="Candidate skill",
        source_hypothesis_id="h-1",
        source_genome_id="g-1",
        intended_problem="Repeated summary flow",
        expected_benefit="Optimization",
        implementation_kind="workflow_skill",
        tool_chain=["pdf_reader", "summary_tool"],
        plan_steps=["search", "summarize"],
        heuristic_basis=["search_and_verify"],
    )

    version = SkillVersion(
        version_id="cand-1-v1",
        candidate_id="cand-1",
        version_number=1,
        state="experimental",
    )

    plan = rollout.create_plan(
        candidate=candidate,
        version=version,
        target_node_ids=["node-1", "node-2"],
    )

    applied = rollout.apply_plan(plan)

    assert applied == 2
    assert capability_map.get("node-1").capabilities["cand-1"] == "v1"
    assert capability_map.get("node-2").capabilities["cand-1"] == "v1"
