from assistant.planning.meta_heuristics.compare_strategies import CompareStrategiesMetaHeuristic
from assistant.planning.meta_heuristics.explore_then_optimize import ExploreThenOptimizeMetaHeuristic


def test_explore_then_optimize_splits_phases():
    meta = ExploreThenOptimizeMetaHeuristic()
    result = meta.apply(["search_and_verify", "compare_candidates"])

    assert len(result.exploration_phase) == 1
    assert len(result.optimization_phase) >= 1


def test_compare_strategies_returns_candidates():
    meta = CompareStrategiesMetaHeuristic()
    result = meta.apply(["a", "b", "c"])

    assert len(result.candidate_strategies) == 3
