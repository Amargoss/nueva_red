from __future__ import annotations

from assistant.memory.conversation_memory import ConversationMemory
from assistant.memory.episodic_memory import EpisodicMemory
from assistant.memory.profile_memory import ProfileMemory
from assistant.memory.strategic_memory import StrategicMemory
from assistant.orchestration.execution_context import ExecutionContext


class MemoryReader:
    """
    Retrieves governed memory and injects continuity context into the supervisor flow.
    """

    def __init__(
        self,
        *,
        conversation_memory: ConversationMemory | None = None,
        profile_memory: ProfileMemory | None = None,
        episodic_memory: EpisodicMemory | None = None,
        strategic_memory: StrategicMemory | None = None,
    ) -> None:
        self.conversation_memory = conversation_memory or ConversationMemory()
        self.profile_memory = profile_memory or ProfileMemory()
        self.episodic_memory = episodic_memory or EpisodicMemory()
        self.strategic_memory = strategic_memory or StrategicMemory()

    def hydrate(self, context: ExecutionContext) -> None:
        profile_records = self.profile_memory.get_preferences(user_id=context.request.user_id)
        profile_preferences = {
            item["content"]["key"]: item["content"]["value"]
            for item in profile_records
            if item.get("content", {}).get("key")
        }

        operational_records = [
            item
            for item in self.episodic_memory.recent(limit=5)
            if item.get("user_id") == context.request.user_id
        ]
        strategic_match = self.strategic_memory.best_for(context.request.normalized_text)
        conversation_snapshot = [
            item
            for item in self.conversation_memory.persistent_snapshot()[-6:]
            if item.get("user_id") == context.request.user_id
        ]

        context.profile_preferences = profile_preferences
        context.retrieved_memories = []
        context.retrieved_memories.extend(profile_records)
        context.retrieved_memories.extend(operational_records)
        if strategic_match is not None:
            context.retrieved_memories.append(strategic_match)
            context.strategic_hint = strategic_match
        else:
            context.strategic_hint = None
        context.conversation_context = conversation_snapshot

        context.add_audit(
            "memory.retrieved",
            profile_count=len(profile_records),
            operational_count=len(operational_records),
            conversation_count=len(conversation_snapshot),
            strategic_hit=strategic_match is not None,
        )
