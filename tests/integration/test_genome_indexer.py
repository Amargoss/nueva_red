from assistant.genome.genome_indexer import GenomeIndexer
from assistant.learning.experience_models import ExperienceRecord


def test_genome_indexer_indexes_records_into_library():
    indexer = GenomeIndexer()

    records = [
        ExperienceRecord(
            record_id="r1",
            input_text="resume pdf",
            intent="document",
            entities={"raw_text": "resume pdf"},
            plan_steps=["search", "summarize"],
            action_result={"used_tools": ["pdf_reader"]},
            response_text="ok",
            success=True,
            source="pipeline",
        ),
        ExperienceRecord(
            record_id="r2",
            input_text="enciende luz",
            intent="home_control",
            entities={"raw_text": "enciende luz"},
            plan_steps=["detect", "dispatch"],
            action_result={"used_tools": ["home_action"]},
            response_text="ok",
            success=True,
            source="pipeline",
        ),
    ]

    indexed = indexer.index_records(records)

    assert indexed == 2
    assert indexer.genome_library.latest() is not None
