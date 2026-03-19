from assistant.distributed.collective_evaluator import NodeEvaluation
from assistant.distributed.distributed_evolution_manager import DistributedEvolutionManager
from assistant.skills.marketplace.candidate_models import SkillCandidate, SkillVersion


def test_distributed_evolution_manager_runs_collective_promotion():
    manager = DistributedEvolutionManager()

    manager.capability_map.upsert(node_id="node-1", capabilities={})
    manager.capability_map.upsert(node_id="node-2", capabilities={})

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

    evaluations = [
        NodeEvaluation(
            node_id="node-1",
            candidate_id="cand-1",
            success_rate=0.9,
            average_latency_ms=550,
            quality_score=0.84,
        ),
        NodeEvaluation(
            node_id="node-2",
            candidate_id="cand-1",
            success_rate=0.86,
            average_latency_ms=530,
            quality_score=0.81,
        ),
    ]

    result = manager.evolve_distributed(
        candidate=candidate,
        version=version,
        target_node_ids=["node-1", "node-2"],
        node_evaluations=evaluations,
    )

    assert result.collective_evaluation.verdict == "promote"
    record = manager.federated_registry.get("cand-1", "v1")
    assert record is not None
    assert record.state == "validated_distributed"
