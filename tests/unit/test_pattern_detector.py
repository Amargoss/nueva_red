from assistant.curiosity.pattern_detector import PatternDetector
from assistant.learning.experience_models import ExperienceRecord


def test_pattern_detector_detects_frequent_input_and_repeated_plan():
    detector = PatternDetector(min_frequency=3)

    records = [
        ExperienceRecord(
            record_id=f"r{i}",
            input_text="enciende la luz",
            intent="home_control",
            entities={},
            plan_steps=["detect", "respond"],
            action_result={"success": True},
            response_text="ok",
            success=True,
            latency_ms=200,
        )
        for i in range(3)
    ]

    patterns = detector.detect(records)
    types = {pattern.pattern_type for pattern in patterns}

    assert "frequent_input" in types
    assert "repeated_plan" in types


def test_pattern_detector_detects_repeated_failure():
    detector = PatternDetector(repeated_failure_threshold=2)

    records = [
        ExperienceRecord(
            record_id="f1",
            input_text="busca documento x",
            intent="document",
            entities={},
            plan_steps=["search"],
            action_result={"success": False},
            response_text="fallo",
            success=False,
            latency_ms=500,
        ),
        ExperienceRecord(
            record_id="f2",
            input_text="busca documento x",
            intent="document",
            entities={},
            plan_steps=["search"],
            action_result={"success": False},
            response_text="fallo",
            success=False,
            latency_ms=550,
        ),
    ]

    patterns = detector.detect(records)
    assert any(pattern.pattern_type == "repeated_failure" for pattern in patterns)


def test_pattern_detector_detects_high_latency():
    detector = PatternDetector(high_latency_ms=1000)

    records = [
        ExperienceRecord(
            record_id="l1",
            input_text="a",
            intent="conversation",
            entities={},
            plan_steps=["respond"],
            action_result={"success": True},
            response_text="ok",
            success=True,
            latency_ms=120,
        ),
        ExperienceRecord(
            record_id="l2",
            input_text="b",
            intent="conversation",
            entities={},
            plan_steps=["respond"],
            action_result={"success": True},
            response_text="ok",
            success=True,
            latency_ms=150,
        ),
        ExperienceRecord(
            record_id="l3",
            input_text="c",
            intent="conversation",
            entities={},
            plan_steps=["respond"],
            action_result={"success": True},
            response_text="ok",
            success=True,
            latency_ms=2500,
        ),
    ]

    patterns = detector.detect(records)
    assert any(pattern.pattern_type == "high_latency" for pattern in patterns)
