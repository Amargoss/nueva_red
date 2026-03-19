from assistant.learning.principle_library import PrincipleLibrary
from assistant.learning.theory_engine import Theory


def test_principle_library_extracts_principles_from_theory():
    library = PrincipleLibrary()

    theory = Theory(
        theory_id="t-1",
        title="Tool chain theory",
        statement="Compactar ayuda",
        scope="tool_chain_optimization",
        supporting_hypothesis_ids=["h-1"],
        supporting_experiment_ids=["exp-1"],
        confidence=0.82,
        principles=[
            "Cadenas repetidas son candidatas a compactación.",
            "La evidencia debe preceder la generalización.",
        ],
    )

    principles = library.extract_from_theory(theory)
    for principle in principles:
        library.add(principle)

    assert len(principles) == 2
    assert len(library.by_scope("tool_chain_optimization")) == 2
