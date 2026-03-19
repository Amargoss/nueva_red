from assistant.genome.genome_library import GenomeLibrary
from assistant.genome.task_genome import TaskGenome


def test_genome_library_stores_and_filters():
    library = GenomeLibrary()

    genome = TaskGenome(
        genome_id="g-1",
        mission_type="document_reasoning",
        input_text="resume este pdf",
        intent="document",
        entities={},
        constraints={},
        plan_steps=["search", "summarize"],
        tool_chain=["pdf_reader"],
        suggested_heuristics=["search_and_verify"],
        expected_outcome="successful_resolution",
        tags=["document"],
    )

    library.add(genome)

    assert library.latest() is not None
    assert len(library.find_by_mission_type("document_reasoning")) == 1
    assert len(library.find_by_intent("document")) == 1
    assert len(library.find_by_tag("document")) == 1
