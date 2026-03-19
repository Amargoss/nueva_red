from __future__ import annotations

from copy import deepcopy

from assistant.genome.task_genome import TaskGenome


class GenomeMutator:
    """
    Applies controlled mutations to task genomes.

    These mutations are structural suggestions, not live deployments.
    """

    def mutate_remove_redundant_step(self, genome: TaskGenome) -> TaskGenome:
        clone = deepcopy(genome)

        unique_steps: list[str] = []
        for step in clone.plan_steps:
            if step not in unique_steps:
                unique_steps.append(step)

        clone.plan_steps = unique_steps
        clone.metadata["mutation"] = "remove_redundant_step"
        return clone

    def mutate_add_heuristic(self, genome: TaskGenome, heuristic_name: str) -> TaskGenome:
        clone = deepcopy(genome)
        if heuristic_name not in clone.suggested_heuristics:
            clone.suggested_heuristics.append(heuristic_name)
        clone.metadata["mutation"] = "add_heuristic"
        return clone

    def mutate_promote_tool_chain(self, genome: TaskGenome) -> TaskGenome:
        clone = deepcopy(genome)
        if clone.tool_chain and "tool_chain_candidate" not in clone.tags:
            clone.tags.append("tool_chain_candidate")
        clone.metadata["mutation"] = "promote_tool_chain"
        return clone
