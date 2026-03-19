from assistant.learning.hypothesis_models import Hypothesis
from assistant.memory.hypothesis_memory import HypothesisMemory


def test_hypothesis_memory_stores_and_summarizes():
    memory = HypothesisMemory()

    memory.add(
        Hypothesis(
            hypothesis_id="h-1",
            question_id="q-1",
            title="Reducir latencia",
            claim="Compactar plan reduce latencia",
            expected_effect="Menor tiempo de respuesta",
            confidence=0.8,
            test_strategy="compare_original_plan_vs_compacted_plan",
            status="confirmed",
        )
    )
    memory.add(
        Hypothesis(
            hypothesis_id="h-2",
            question_id="q-2",
            title="Optimizar tools",
            claim="La cadena puede simplificarse",
            expected_effect="Menor costo",
            confidence=0.7,
            test_strategy="compare_tool_chain_variants",
            status="inconclusive",
        )
    )

    summary = memory.summary()

    assert summary["total_hypotheses"] == 2
    assert summary["status_distribution"]["confirmed"] == 1
    assert summary["status_distribution"]["inconclusive"] == 1
