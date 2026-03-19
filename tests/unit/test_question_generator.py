from assistant.curiosity.pattern_detector import DetectedPattern
from assistant.curiosity.question_generator import QuestionGenerator


def test_question_generator_transforms_patterns_into_questions():
    generator = QuestionGenerator()

    patterns = [
        DetectedPattern(
            pattern_type="repeated_failure",
            key="busca documento x",
            evidence_count=3,
            description="falla repetidamente",
            confidence=0.8,
        ),
        DetectedPattern(
            pattern_type="repeated_plan",
            key="search > summarize",
            evidence_count=4,
            description="plan repetido",
            confidence=0.7,
        ),
    ]

    questions = generator.generate(patterns)

    assert len(questions) == 2
    assert questions[0].question_type in {"failure_analysis", "plan_compaction"}
    assert all(question.priority > 0 for question in questions)
