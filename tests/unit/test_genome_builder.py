from assistant.genome.genome_builder import GenomeBuilder
from assistant.learning.experience_models import ExperienceRecord


def test_genome_builder_builds_genome_from_experience():
    builder = GenomeBuilder()

    record = ExperienceRecord(
        record_id="r-1",
        input_text="resume este pdf",
        intent="document",
        entities={"file": "x.pdf"},
        plan_steps=["search", "summarize"],
        action_result={"success": True, "used_tools": ["pdf_reader", "summary_tool"]},
        response_text="ok",
        success=True,
        latency_ms=800,
        source="pipeline",
    )

    genome = builder.build_from_experience(record)

    assert genome.genome_id == "genome-r-1"
    assert genome.intent == "document"
    assert "search_and_verify" in genome.suggested_heuristics
    assert "pdf_reader" in genome.tool_chain
