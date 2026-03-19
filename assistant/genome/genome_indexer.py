from __future__ import annotations

from assistant.genome.genome_builder import GenomeBuilder
from assistant.genome.genome_library import GenomeLibrary
from assistant.learning.experience_models import ExperienceRecord


class GenomeIndexer:
    """
    Indexes structured experience into the genome library.
    """

    def __init__(
        self,
        *,
        genome_builder: GenomeBuilder | None = None,
        genome_library: GenomeLibrary | None = None,
    ) -> None:
        self.genome_builder = genome_builder or GenomeBuilder()
        self.genome_library = genome_library or GenomeLibrary()

    def index_records(self, records: list[ExperienceRecord]) -> int:
        count = 0
        for record in records:
            genome = self.genome_builder.build_from_experience(record)
            self.genome_library.add(genome)
            count += 1
        return count
