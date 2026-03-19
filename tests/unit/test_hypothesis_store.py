from assistant.learning.hypothesis_models import Hypothesis
from assistant.learning.hypothesis_store import HypothesisStore


def test_hypothesis_store_adds_and_updates_status():
    store = HypothesisStore()

    hypothesis = Hypothesis(
        hypothesis_id="h-1",
        question_id="q-1",
        title="Reducir plan",
        claim="Reducir pasos disminuirá fallos",
        expected_effect="Menos errores",
        confidence=0.72,
        test_strategy="compare_short_vs_long",
    )

    store.add(hypothesis)

    assert store.latest() is not None
    assert store.latest().hypothesis_id == "h-1"

    changed = store.update_status("h-1", "tested")
    assert changed is True
    assert store.latest().status == "tested"
