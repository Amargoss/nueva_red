from __future__ import annotations

from assistant.genome.task_genome import TaskGenome
from assistant.learning.hypothesis_models import Hypothesis
from assistant.skills.marketplace.candidate_models import SkillCandidate


class CandidateBuilder:
    """
    Builds skill candidates from evolutionary evidence.
    """

    def build(
        self,
        *,
        hypothesis: Hypothesis,
        genome: TaskGenome,
    ) -> SkillCandidate:
        return SkillCandidate(
            candidate_id=f"cand-{hypothesis.hypothesis_id}",
            name=f"{genome.mission_type}_{hypothesis.hypothesis_id}",
            description=f"Candidate derived from hypothesis '{hypothesis.title}'",
            source_hypothesis_id=hypothesis.hypothesis_id,
            source_genome_id=genome.genome_id,
            intended_problem=hypothesis.claim,
            expected_benefit=hypothesis.expected_effect,
            implementation_kind="workflow_skill",
            tool_chain=list(genome.tool_chain),
            plan_steps=list(genome.plan_steps),
            heuristic_basis=list(genome.suggested_heuristics),
            tags=list(genome.tags),
            metadata={
                "genome_signature": genome.signature(),
                "hypothesis_confidence": hypothesis.confidence,
            },
        )
