from assistant.memory.conversation_memory import ConversationMemory


def test_conversation_memory_adds_turns() -> None:
    memory = ConversationMemory(max_turns=3)

    memory.add_turn("user", "hola")
    memory.add_turn("assistant", "hola, ¿en qué puedo ayudarte?")

    turns = memory.recent_turns()

    assert len(turns) == 2
    assert turns[0].speaker == "user"
    assert turns[1].speaker == "assistant"
