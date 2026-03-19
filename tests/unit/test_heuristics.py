from assistant.planning.heuristics.compare_candidates import CompareCandidatesHeuristic
from assistant.planning.heuristics.divide_and_conquer import DivideAndConquerHeuristic
from assistant.planning.heuristics.iterative_refinement import IterativeRefinementHeuristic
from assistant.planning.heuristics.search_and_verify import SearchAndVerifyHeuristic


def test_divide_and_conquer_splits_plan():
    heuristic = DivideAndConquerHeuristic()
    result = heuristic.apply(["a", "b", "c", "d"])

    assert len(result.subproblems) == 2


def test_search_and_verify_separates_search_phase():
    heuristic = SearchAndVerifyHeuristic()
    result = heuristic.apply(["search", "verify", "respond"])

    assert "search" in result.search_phase
    assert "verify" in result.verify_phase


def test_iterative_refinement_creates_rounds():
    heuristic = IterativeRefinementHeuristic()
    result = heuristic.apply(["step1", "step2"])

    assert len(result.refinement_rounds) == 2


def test_compare_candidates_creates_candidate_list():
    heuristic = CompareCandidatesHeuristic()
    result = heuristic.apply(["step1", "step2"])

    assert len(result.candidates) == 2
