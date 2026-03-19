from assistant.core.dialogue_manager import DialogueManager
from assistant.memory.conversation_memory import ConversationMemory


def test_dialogue_manager_records_context() -> None:
    manager = DialogueManager(ConversationMemory())

    manager.record_user_message("hola")
    manager.record_assistant_message("hola")

    context = manager.recent_context()

    assert len(context) == 2
    assert context[0]["speaker"] == "user"
    assert context[1]["speaker"] == "assistant"
