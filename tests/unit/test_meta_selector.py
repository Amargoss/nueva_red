from assistant.genome.task_genome import TaskGenome
from assistant.learning.theory_engine import Theory
from assistant.planning.meta_heuristics.meta_selector import MetaHeuristicSelector


def test_meta_selector_chooses_compare_strategies_when_many_heuristics():
    selector = MetaHeuristicSelector()

    genome = TaskGenome(
        genome_id="g-1",
        mission_type="document_reasoning",
        input_text="resume pdf",
        intent="document",
        entities={},
        constraints={},
        plan_steps=["search", "summarize"],
        tool_chain=["pdf_reader"],
        suggested_heuristics=["search_and_verify", "compare_candidates", "iterative_refinement"],
        expected_outcome="successful_resolution",
    )

    theory = Theory(
        theory_id="t-1",
        title="Theory",
        statement="x",
        scope="plan_optimization",
        supporting_hypothesis_ids=["h-1"],
        supporting_experiment_ids=["exp-1"],
        confidence=0.8,
    )

    selected = selector.select(genome=genome, theories=[theory])
    assert selected == "compare_strategies"
