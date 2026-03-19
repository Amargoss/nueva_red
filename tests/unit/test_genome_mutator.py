from assistant.genome.genome_mutator import GenomeMutator
from assistant.genome.task_genome import TaskGenome


def test_genome_mutator_removes_redundant_steps():
    mutator = GenomeMutator()

    genome = TaskGenome(
        genome_id="g-1",
        mission_type="general_problem_solving",
        input_text="haz algo",
        intent="conversation",
        entities={},
        constraints={},
        plan_steps=["search", "search", "respond"],
        tool_chain=[],
        suggested_heuristics=["search_and_verify"],
        expected_outcome="successful_resolution",
    )

    mutated = mutator.mutate_remove_redundant_step(genome)

    assert mutated.plan_steps == ["search", "respond"]
    assert mutated.metadata["mutation"] == "remove_redundant_step"
