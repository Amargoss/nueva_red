from __future__ import annotations

from assistant.memory.conversation_memory import ConversationMemory
from assistant.memory.episodic_memory import EpisodicMemory
from assistant.memory.memory_policy import MemoryPolicy
from assistant.memory.profile_memory import ProfileMemory
from assistant.memory.strategic_memory import StrategicMemory
from assistant.orchestration.execution_context import ExecutionContext, MemoryScope


class MemoryWriter:
    """
    Persists governed memory only when the supervisor memory gate allowed it.
    """

    def __init__(
        self,
        *,
        conversation_memory: ConversationMemory | None = None,
        profile_memory: ProfileMemory | None = None,
        episodic_memory: EpisodicMemory | None = None,
        strategic_memory: StrategicMemory | None = None,
        policy: MemoryPolicy | None = None,
    ) -> None:
        self.conversation_memory = conversation_memory or ConversationMemory()
        self.profile_memory = profile_memory or ProfileMemory()
        self.episodic_memory = episodic_memory or EpisodicMemory()
        self.strategic_memory = strategic_memory or StrategicMemory()
        self.policy = policy or MemoryPolicy()

    def write(self, context: ExecutionContext) -> None:
        if not context.final_response or not context.memory_write_allowed:
            return

        scope = MemoryScope.CONVERSATION
        if context.policy is not None:
            scope = context.policy.memory_scope

        if scope == MemoryScope.NONE:
            return

        decision = self.policy.decide(context)
        if not decision.should_persist:
            context.memory_update = self.policy.to_memory_update(decision, scope=scope)
            context.add_audit("memory.skipped", scope=scope.value, reason=decision.reason)
            return

        for record in decision.records:
            if record.memory_kind.value == "conversation":
                self.conversation_memory.add_turn(
                    "user",
                    context.request.normalized_text,
                    user_id=context.request.user_id,
                    session_id=context.request.session_id,
                )
                self.conversation_memory.add_turn(
                    "assistant",
                    context.final_response,
                    user_id=context.request.user_id,
                    session_id=context.request.session_id,
                )
            elif record.memory_kind.value == "profile":
                key = str(record.content.get("key", "preference"))
                value = str(record.content.get("value", ""))
                self.profile_memory.save_preference(user_id=context.request.user_id, key=key, value=value)
            elif record.memory_kind.value == "operational":
                self.episodic_memory.add_episode(record.to_dict())
            elif record.memory_kind.value == "strategic":
                self.strategic_memory.save_strategy(record.to_dict())

        context.memory_update = self.policy.to_memory_update(decision, scope=scope)
        context.add_audit(
            "memory.updated",
            scope=scope.value,
            persisted=True,
            record_count=len(decision.records),
        )
