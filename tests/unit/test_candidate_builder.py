from assistant.genome.task_genome import TaskGenome
from assistant.learning.hypothesis_models import Hypothesis
from assistant.skills.marketplace.candidate_builder import CandidateBuilder


def test_candidate_builder_creates_skill_candidate():
    builder = CandidateBuilder()

    hypothesis = Hypothesis(
        hypothesis_id="h-1",
        question_id="q-1",
        title="Compactar plan",
        claim="El flujo puede convertirse en skill reusable",
        expected_effect="Reducir pasos repetidos",
        confidence=0.8,
        test_strategy="compare_original_plan_vs_compacted_plan",
    )

    genome = TaskGenome(
        genome_id="g-1",
        mission_type="document_reasoning",
        input_text="resume este pdf",
        intent="document",
        entities={},
        constraints={},
        plan_steps=["search", "summarize"],
        tool_chain=["pdf_reader", "summary_tool"],
        suggested_heuristics=["search_and_verify"],
        expected_outcome="successful_resolution",
    )

    candidate = builder.build(hypothesis=hypothesis, genome=genome)

    assert candidate.source_hypothesis_id == "h-1"
    assert candidate.source_genome_id == "g-1"
    assert candidate.implementation_kind == "workflow_skill"
