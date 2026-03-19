from assistant.curiosity.question_generator import CuriosityQuestion
from assistant.learning.hypothesis_engine import HypothesisEngine


def test_hypothesis_engine_generates_testable_hypotheses():
    engine = HypothesisEngine()

    questions = [
        CuriosityQuestion(
            question_id="q-1",
            question_type="failure_analysis",
            question_text="¿Por qué falla repetidamente?",
            source_pattern_type="repeated_failure",
            priority=0.9,
            pattern_key="busca documento x",
        ),
        CuriosityQuestion(
            question_id="q-2",
            question_type="plan_compaction",
            question_text="¿Puede compactarse este plan?",
            source_pattern_type="repeated_plan",
            priority=0.7,
            pattern_key="search > summarize",
        ),
    ]

    hypotheses = engine.generate(questions)

    assert len(hypotheses) == 2
    assert all(hypothesis.test_strategy for hypothesis in hypotheses)
    assert hypotheses[0].question_id == "q-1"
