from assistant.learning.inquiry_engine import InquiryEngine
from assistant.learning.theory_engine import Theory


def test_inquiry_engine_generates_follow_up_questions():
    engine = InquiryEngine()

    theory = Theory(
        theory_id="theory-h1",
        title="Plan optimization theory",
        statement="Reducir pasos mejora el rendimiento",
        scope="plan_optimization",
        supporting_hypothesis_ids=["h-1"],
        supporting_experiment_ids=["exp-1"],
        confidence=0.8,
    )

    inquiries = engine.generate_from_theories([theory])

    assert len(inquiries) >= 2
    assert any(inquiry.inquiry_type == "generalization_test" for inquiry in inquiries)
    assert any(inquiry.inquiry_type == "boundary_condition" for inquiry in inquiries)
