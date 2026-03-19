from assistant.genome.task_genome import TaskGenome


def test_task_genome_signature_is_stable():
    genome = TaskGenome(
        genome_id="g-1",
        mission_type="document_reasoning",
        input_text="resume este pdf",
        intent="document",
        entities={},
        constraints={},
        plan_steps=["search", "summarize"],
        tool_chain=["search_tool"],
        suggested_heuristics=["search_and_verify"],
        expected_outcome="successful_resolution",
    )

    signature = genome.signature()

    assert "document_reasoning" in signature
    assert "search|summarize" in signature
