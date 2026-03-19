from __future__ import annotations

from assistant.memory.conversation_memory import ConversationMemory


class DialogueManager:
    def __init__(self, memory: ConversationMemory) -> None:
        self.memory = memory

    def record_user_message(self, text: str) -> None:
        self.memory.add_turn("user", text)

    def record_assistant_message(self, text: str) -> None:
        self.memory.add_turn("assistant", text)

    def recent_context(self) -> list[dict]:
        return [
            {
                "speaker": turn.speaker,
                "text": turn.text,
                "timestamp": turn.timestamp.isoformat(),
            }
            for turn in self.memory.recent_turns()
        ]
