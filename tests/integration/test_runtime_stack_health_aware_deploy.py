from pathlib import Path

from assistant.skills.marketplace.candidate_models import SkillCandidate, SkillVersion
from assistant.runtime.runtime_stack import build_runtime_stack


class MockKernel:
    def process_text(self, *, text, target_device_id=None):
        return {
            "text": text,
            "intent": "conversation",
            "response_text": "ok",
            "source_mode": "planned",
        }


def test_runtime_stack_health_aware_deploy_skips_unhealthy_nodes(tmp_path: Path):
    stack = build_runtime_stack(
        cognitive_kernel=MockKernel(),
        persistent=True,
        base_dir=tmp_path,
    )

    stack.capability_map.upsert(node_id="node-healthy", capabilities={})
    stack.capability_map.upsert(node_id="node-bad", capabilities={})

    stack.heartbeat_monitor.ingest(
        node_id="node-healthy",
        payload={"cpu": 0.2, "memory_pressure": 0.3, "online": True},
    )
    stack.heartbeat_monitor.ingest(
        node_id="node-bad",
        payload={"cpu": 0.95, "memory_pressure": 0.95, "online": True},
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

    result = stack.runtime_deployer.deploy(
        candidate=candidate,
        version=version,
        target_node_ids=["node-healthy", "node-bad"],
    )

    assert "node-healthy" in result.deployed_nodes
    assert "node-bad" in result.skipped_nodes
