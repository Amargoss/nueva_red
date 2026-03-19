from assistant.distributed.collective_evaluator import CollectiveEvaluator, NodeEvaluation


def test_collective_evaluator_promotes_good_candidate():
    evaluator = CollectiveEvaluator()

    node_evaluations = [
        NodeEvaluation(
            node_id="node-1",
            candidate_id="cand-1",
            success_rate=0.9,
            average_latency_ms=500,
            quality_score=0.85,
        ),
        NodeEvaluation(
            node_id="node-2",
            candidate_id="cand-1",
            success_rate=0.82,
            average_latency_ms=540,
            quality_score=0.8,
        ),
    ]

    result = evaluator.evaluate("cand-1", node_evaluations)

    assert result.verdict == "promote"
    assert result.node_count == 2
