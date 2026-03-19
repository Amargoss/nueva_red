from __future__ import annotations

from assistant.curiosity.question_generator import CuriosityQuestion
from assistant.learning.hypothesis_models import Hypothesis


class HypothesisEngine:
    """
    Converts prioritized curiosity questions into simple, testable hypotheses.
    """

    def generate(self, questions: list[CuriosityQuestion]) -> list[Hypothesis]:
        hypotheses: list[Hypothesis] = []

        for index, question in enumerate(questions, start=1):
            if question.question_type == "failure_analysis":
                hypotheses.append(
                    Hypothesis(
                        hypothesis_id=f"h-{index}",
                        question_id=question.question_id,
                        title="Revisar causa de fallos repetidos",
                        claim=f"Existe una causa estable detrás de los fallos asociados a '{question.pattern_key}'.",
                        expected_effect="Identificar causa y reducir la tasa de fallo.",
                        confidence=min(1.0, question.priority),
                        test_strategy="repeat_and_compare_failure_context",
                        metadata={"source_pattern_key": question.pattern_key},
                    )
                )

            elif question.question_type == "latency_analysis":
                hypotheses.append(
                    Hypothesis(
                        hypothesis_id=f"h-{index}",
                        question_id=question.question_id,
                        title="Reducir latencia anómala",
                        claim="La latencia alta se debe a una secuencia de ejecución o contexto repetible.",
                        expected_effect="Reducir el tiempo de respuesta promedio.",
                        confidence=min(1.0, question.priority),
                        test_strategy="compare_fast_vs_slow_execution_context",
                        metadata={"source_pattern_key": question.pattern_key},
                    )
                )

            elif question.question_type == "plan_compaction":
                hypotheses.append(
                    Hypothesis(
                        hypothesis_id=f"h-{index}",
                        question_id=question.question_id,
                        title="Compactar plan repetido",
                        claim=f"El plan '{question.pattern_key}' puede convertirse en una abstracción reutilizable más corta.",
                        expected_effect="Reducir complejidad y aumentar reutilización.",
                        confidence=min(1.0, question.priority),
                        test_strategy="compare_original_plan_vs_compacted_plan",
                        metadata={"source_pattern_key": question.pattern_key},
                    )
                )

            elif question.question_type == "tool_chain_optimization":
                hypotheses.append(
                    Hypothesis(
                        hypothesis_id=f"h-{index}",
                        question_id=question.question_id,
                        title="Optimizar cadena de tools",
                        claim=f"La cadena '{question.pattern_key}' contiene pasos redundantes o agrupables.",
                        expected_effect="Reducir latencia o costo operativo.",
                        confidence=min(1.0, question.priority),
                        test_strategy="compare_tool_chain_variants",
                        metadata={"source_pattern_key": question.pattern_key},
                    )
                )

            elif question.question_type == "automation_opportunity":
                hypotheses.append(
                    Hypothesis(
                        hypothesis_id=f"h-{index}",
                        question_id=question.question_id,
                        title="Encapsular tarea frecuente",
                        claim=f"La entrada frecuente '{question.pattern_key}' puede convertirse en una capacidad reusable.",
                        expected_effect="Reducir pasos repetidos y mejorar respuesta.",
                        confidence=min(1.0, question.priority),
                        test_strategy="compare_repeated_manual_flow_vs_candidate_skill",
                        metadata={"source_pattern_key": question.pattern_key},
                    )
                )

        return hypotheses
