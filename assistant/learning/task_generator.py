from __future__ import annotations

from assistant.curiosity.question_generator import CuriosityQuestion


class TaskGenerator:
    """
    Generates learning tasks from curiosity questions and confirmed areas of interest.
    """

    def generate_from_questions(self, questions: list[CuriosityQuestion]) -> list[str]:
        tasks: list[str] = []

        for question in questions:
            if question.question_type == "failure_analysis":
                tasks.append(f"investigate_failure:{question.pattern_key}")
            elif question.question_type == "latency_analysis":
                tasks.append("investigate_latency")
            elif question.question_type == "plan_compaction":
                tasks.append(f"compact_plan:{question.pattern_key}")
            elif question.question_type == "tool_chain_optimization":
                tasks.append(f"optimize_tools:{question.pattern_key}")
            elif question.question_type == "automation_opportunity":
                tasks.append(f"candidate_skill:{question.pattern_key}")

        return tasks
