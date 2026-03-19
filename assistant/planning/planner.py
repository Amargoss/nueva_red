from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

from assistant.genome.genome_builder import GenomeBuilder
from assistant.genome.genome_library import GenomeLibrary
from assistant.learning.experience_models import ExperienceRecord
from assistant.planning.heuristics.heuristic_selector import HeuristicSelector


@dataclass(slots=True)
class Plan:
    steps: list[str]
    intent: str | None = None
    entities: dict[str, Any] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)


class Planner(ABC):
    @abstractmethod
    def plan(self, intent: str | None, entities: dict[str, Any]) -> Plan:
        raise NotImplementedError


class LegacyPlanningAdapter(Planner):
    def __init__(self, legacy_planner: Any) -> None:
        self.legacy_planner = legacy_planner

    def plan(self, intent: str | None, entities: dict[str, Any]) -> Plan:
        raw = self.legacy_planner.plan(intent, entities)

        if isinstance(raw, Plan):
            return raw

        steps = getattr(raw, "steps", None)
        if isinstance(steps, list):
            return Plan(
                steps=[str(step) for step in steps],
                intent=intent,
                entities=entities,
            )

        if isinstance(raw, list):
            return Plan(
                steps=[str(step) for step in raw],
                intent=intent,
                entities=entities,
            )

        return Plan(
            steps=["respond"],
            intent=intent,
            entities=entities,
            metadata={"adapter_fallback": True},
        )


class GenomeAwarePlanner(Planner):
    """
    Planner that enriches planning with task genome and heuristics.
    """

    def __init__(
        self,
        *,
        base_planner: Planner | Any,
        heuristic_selector: HeuristicSelector | None = None,
        genome_builder: GenomeBuilder | None = None,
        genome_library: GenomeLibrary | None = None,
    ) -> None:
        self.base_planner = base_planner if isinstance(base_planner, Planner) else LegacyPlanningAdapter(base_planner)
        self.heuristic_selector = heuristic_selector or HeuristicSelector()
        self.genome_builder = genome_builder or GenomeBuilder()
        self.genome_library = genome_library or GenomeLibrary()

    def plan(self, intent: str | None, entities: dict[str, Any]) -> Plan:
        base_plan = self.base_planner.plan(intent, entities)

        synthetic_record = ExperienceRecord(
            record_id="synthetic-planning-record",
            input_text=str(entities.get("raw_text", intent or "")),
            intent=intent,
            entities=entities,
            plan_steps=list(base_plan.steps),
            action_result={"used_tools": []},
            response_text="",
            success=True,
            source="planner",
        )

        genome = self.genome_builder.build_from_experience(synthetic_record)
        self.genome_library.add(genome)

        heuristic_payload = self.heuristic_selector.apply(genome)

        enriched_steps = list(base_plan.steps)
        if "divide_and_conquer" in heuristic_payload and len(enriched_steps) >= 4:
            enriched_steps = ["decompose_problem"] + enriched_steps

        metadata = dict(base_plan.metadata)
        metadata["genome_id"] = genome.genome_id
        metadata["heuristics"] = list(heuristic_payload.keys())

        return Plan(
            steps=enriched_steps,
            intent=base_plan.intent,
            entities=base_plan.entities,
            metadata=metadata,
        )
