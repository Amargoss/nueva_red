from __future__ import annotations

from assistant.genome.task_genome import TaskGenome
from assistant.learning.experience_models import ExperienceRecord


class GenomeBuilder:
    """
    Builds task genomes from structured experience.
    """

    def build_from_experience(self, record: ExperienceRecord) -> TaskGenome:
        tool_chain = self._extract_tool_chain(record)
        suggested_heuristics = self._suggest_heuristics(record)

        mission_type = self._resolve_mission_type(record)
        expected_outcome = self._expected_outcome(record)

        return TaskGenome(
            genome_id=f"genome-{record.record_id}",
            mission_type=mission_type,
            input_text=record.input_text,
            intent=record.intent,
            entities=record.entities,
            constraints=self._infer_constraints(record),
            plan_steps=list(record.plan_steps),
            tool_chain=tool_chain,
            suggested_heuristics=suggested_heuristics,
            expected_outcome=expected_outcome,
            tags=self._infer_tags(record),
            metadata={
                "source_record_id": record.record_id,
                "source": record.source,
                "latency_ms": record.latency_ms,
            },
        )

    def _extract_tool_chain(self, record: ExperienceRecord) -> list[str]:
        action_result = record.action_result or {}
        used_tools = action_result.get("used_tools", [])
        if isinstance(used_tools, list):
            return [str(tool) for tool in used_tools]
        return []

    def _suggest_heuristics(self, record: ExperienceRecord) -> list[str]:
        if len(record.plan_steps) >= 4:
            return ["divide_and_conquer", "iterative_refinement"]

        if record.intent == "document":
            return ["search_and_verify", "compare_candidates"]

        if record.intent == "home_control":
            return ["iterative_refinement"]

        return ["search_and_verify"]

    def _resolve_mission_type(self, record: ExperienceRecord) -> str:
        if record.intent == "home_control":
            return "environment_actuation"
        if record.intent == "document":
            return "document_reasoning"
        if record.intent == "conversation":
            return "dialogue"
        return "general_problem_solving"

    def _expected_outcome(self, record: ExperienceRecord) -> str:
        if record.success:
            return "successful_resolution"
        return "improved_resolution"

    def _infer_constraints(self, record: ExperienceRecord) -> dict[str, object]:
        return {
            "target_device_required": record.target_device_id is not None,
            "latency_sensitive": (record.latency_ms or 0) > 1000,
            "multi_step": len(record.plan_steps) > 1,
        }

    def _infer_tags(self, record: ExperienceRecord) -> list[str]:
        tags: list[str] = []
        if record.intent:
            tags.append(str(record.intent))
        if record.target_device_id:
            tags.append("device_targeted")
        if len(record.plan_steps) > 2:
            tags.append("multi_step")
        if not record.success:
            tags.append("failure_case")
        return tags
