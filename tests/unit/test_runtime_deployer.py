from assistant.distributed.federated_skill_registry import FederatedSkillRegistry
from assistant.distributed.node_capability_map import NodeCapabilityMap
from assistant.distributed.runtime_deployer import RuntimeNodeDeployer
from assistant.skills.marketplace.candidate_models import SkillCandidate, SkillVersion


def test_runtime_node_deployer_deploys_to_registered_nodes():
    capability_map = NodeCapabilityMap()
    registry = FederatedSkillRegistry()

    capability_map.upsert(node_id="node-1", capabilities={})
    capability_map.upsert(node_id="node-2", capabilities={})

    deployer = RuntimeNodeDeployer(
        capability_map=capability_map,
        federated_registry=registry,
    )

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
    )

    result = deployer.deploy(
        candidate=candidate,
        version=version,
        target_node_ids=["node-1", "node-2"],
    )

    assert result.success is True
    assert registry.get("cand-1", "v1") is not None
    assert capability_map.get("node-1").capabilities["cand-1"] == "v1"
