from assistant.genome.task_genome import TaskGenome
from assistant.planning.heuristics.heuristic_selector import HeuristicSelector


def test_heuristic_selector_uses_document_defaults():
    selector = HeuristicSelector()

    genome = TaskGenome(
        genome_id="g-1",
        mission_type="document_reasoning",
        input_text="resume pdf",
        intent="document",
        entities={},
        constraints={},
        plan_steps=["search", "summarize"],
        tool_chain=["pdf_reader"],
        suggested_heuristics=[],
        expected_outcome="successful_resolution",
    )

    names = selector.select_names(genome)

    assert "search_and_verify" in names
    assert "compare_candidates" in names
