from __future__ import annotations

from dataclasses import dataclass, field

from assistant.curiosity.pattern_detector import DetectedPattern


@dataclass(slots=True)
class CuriosityQuestion:
    question_id: str
    question_type: str
    question_text: str
    source_pattern_type: str
    priority: float
    pattern_key: str
    metadata: dict[str, str | int | float] = field(default_factory=dict)


class QuestionGenerator:
    """
    Convierte patrones detectados en preguntas internas accionables.
    """

    def generate(self, patterns: list[DetectedPattern]) -> list[CuriosityQuestion]:
        questions: list[CuriosityQuestion] = []

        for index, pattern in enumerate(patterns, start=1):
            if pattern.pattern_type == "frequent_input":
                questions.append(
                    CuriosityQuestion(
                        question_id=f"q-{index}",
                        question_type="automation_opportunity",
                        question_text=f"¿Conviene optimizar o encapsular la entrada frecuente '{pattern.key}'?",
                        source_pattern_type=pattern.pattern_type,
                        priority=self._priority(pattern, base=0.6),
                        pattern_key=pattern.key,
                    )
                )

            elif pattern.pattern_type == "repeated_failure":
                questions.append(
                    CuriosityQuestion(
                        question_id=f"q-{index}",
                        question_type="failure_analysis",
                        question_text=f"¿Por qué la entrada '{pattern.key}' falla repetidamente?",
                        source_pattern_type=pattern.pattern_type,
                        priority=self._priority(pattern, base=0.9),
                        pattern_key=pattern.key,
                    )
                )

            elif pattern.pattern_type == "high_latency":
                questions.append(
                    CuriosityQuestion(
                        question_id=f"q-{index}",
                        question_type="latency_analysis",
                        question_text="¿Qué causa la latencia anormalmente alta en ciertas ejecuciones?",
                        source_pattern_type=pattern.pattern_type,
                        priority=self._priority(pattern, base=0.85),
                        pattern_key=pattern.key,
                    )
                )

            elif pattern.pattern_type == "repeated_plan":
                questions.append(
                    CuriosityQuestion(
                        question_id=f"q-{index}",
                        question_type="plan_compaction",
                        question_text=f"¿Este plan recurrente '{pattern.key}' debería convertirse en una skill reutilizable?",
                        source_pattern_type=pattern.pattern_type,
                        priority=self._priority(pattern, base=0.75),
                        pattern_key=pattern.key,
                    )
                )

            elif pattern.pattern_type == "repeated_tool_chain":
                questions.append(
                    CuriosityQuestion(
                        question_id=f"q-{index}",
                        question_type="tool_chain_optimization",
                        question_text=f"¿La cadena de tools '{pattern.key}' puede compactarse o simplificarse?",
                        source_pattern_type=pattern.pattern_type,
                        priority=self._priority(pattern, base=0.72),
                        pattern_key=pattern.key,
                    )
                )

        questions.sort(key=lambda question: question.priority, reverse=True)
        return questions

    def _priority(self, pattern: DetectedPattern, *, base: float) -> float:
        computed = base + (pattern.confidence * 0.3) + min(0.2, pattern.evidence_count * 0.02)
        return round(min(1.0, computed), 3)
