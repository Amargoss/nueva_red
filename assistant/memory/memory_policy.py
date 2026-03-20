from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from assistant.memory.contracts import MemoryKind, MemoryRecord, new_memory_id
from assistant.memory.memory_scores import recency_score, utility_score
from assistant.orchestration.execution_context import ExecutionContext, MemoryScope, MemoryWriteDecision


@dataclass(slots=True, frozen=True)
class MemoryPolicyDecision:
    should_persist: bool
    reason: str
    records: list[MemoryRecord]


class MemoryPolicy:
    """
    Decides whether an interaction is worth persisting and in which memory lanes.
    """

    def __init__(self, *, utility_threshold: float = 0.45) -> None:
        self.utility_threshold = utility_threshold

    def decide(self, context: ExecutionContext) -> MemoryPolicyDecision:
        if not context.memory_write_allowed:
            return MemoryPolicyDecision(False, "memory_gate_blocked", [])
        if not context.final_response:
            return MemoryPolicyDecision(False, "missing_final_response", [])
        if context.policy is None or context.policy.memory_scope == MemoryScope.NONE:
            return MemoryPolicyDecision(False, "memory_scope_none", [])

        now = datetime.now(timezone.utc)
        text = context.request.normalized_text.strip()
        assistant_response = context.final_response.strip()
        if len(text) < 4 and len(assistant_response) < 4:
            return MemoryPolicyDecision(False, "interaction_too_small", [])

        score = utility_score(
            text=text,
            assistant_response=assistant_response,
            mission_risk=1 if context.classification is None else context.classification.risk_level,
            tool_count=len(context.tool_results),
            success=all(result.success for result in context.tool_results) if context.tool_results else True,
        )
        profile_record = self._profile_record(context=context, text=text, now=now)
        if score < self.utility_threshold and profile_record is None:
            return MemoryPolicyDecision(False, "low_utility", [])

        records: list[MemoryRecord] = []
        if profile_record is not None:
            records.append(profile_record)

        records.append(
            MemoryRecord(
                memory_id=new_memory_id("conv"),
                user_id=context.request.user_id,
                memory_kind=MemoryKind.CONVERSATION,
                content={
                    "request": text,
                    "response": assistant_response,
                    "session_id": context.request.session_id,
                },
                utility_score=score,
                recency_score=recency_score(created_at=now, now=now, half_life_hours=6),
                created_at=now.isoformat(),
                expires_at=(now + timedelta(days=3)).isoformat(),
                tags=("conversation", context.request.source),
                source="memory_writer",
                metadata={"scope": context.policy.memory_scope.value},
            )
        )

        if context.policy.memory_scope in {MemoryScope.EPISODIC, MemoryScope.PERSISTENT}:
            records.append(
                MemoryRecord(
                    memory_id=new_memory_id("ops"),
                    user_id=context.request.user_id,
                    memory_kind=MemoryKind.OPERATIONAL,
                    content={
                        "request": text,
                        "response": assistant_response,
                        "tool_results": [result.result for result in context.tool_results if result.success],
                    },
                    utility_score=score,
                    recency_score=recency_score(created_at=now, now=now, half_life_hours=72),
                    created_at=now.isoformat(),
                    expires_at=(now + timedelta(days=30)).isoformat(),
                    tags=("operational", context.policy.mission_type.value),
                    source="memory_writer",
                    metadata={"scope": context.policy.memory_scope.value},
                )
            )

        if context.policy.memory_scope == MemoryScope.PERSISTENT or len(context.tool_results) > 0:
            records.append(
                MemoryRecord(
                    memory_id=new_memory_id("strat"),
                    user_id=context.request.user_id,
                    memory_kind=MemoryKind.STRATEGIC,
                    content={
                        "query": text,
                        "response": assistant_response,
                        "successful_tools": [result.tool_name for result in context.tool_results if result.success],
                    },
                    utility_score=min(score + 0.1, 1.0),
                    recency_score=recency_score(created_at=now, now=now, half_life_hours=168),
                    created_at=now.isoformat(),
                    expires_at=None,
                    tags=("strategic", context.policy.mission_type.value),
                    source="memory_writer",
                    metadata={"scope": context.policy.memory_scope.value},
                )
            )

        return MemoryPolicyDecision(True, "memory_policy_selected_records", records)

    def to_memory_update(self, decision: MemoryPolicyDecision, *, scope: MemoryScope) -> MemoryWriteDecision:
        return MemoryWriteDecision(
            scope=scope,
            should_persist=decision.should_persist,
            records=[record.to_dict() for record in decision.records],
            reason=decision.reason,
        )

    def _profile_record(self, *, context: ExecutionContext, text: str, now: datetime) -> MemoryRecord | None:
        preference = self._extract_profile_preference(text)
        if preference is None:
            return None
        key, value = preference
        return MemoryRecord(
            memory_id=new_memory_id("profile"),
            user_id=context.request.user_id,
            memory_kind=MemoryKind.PROFILE,
            content={"key": key, "value": value},
            utility_score=1.0,
            recency_score=recency_score(created_at=now, now=now, half_life_hours=720),
            created_at=now.isoformat(),
            expires_at=None,
            tags=("profile", key),
            source="memory_writer",
            metadata={"scope": context.policy.memory_scope.value},
        )

    def _extract_profile_preference(self, text: str) -> tuple[str, str] | None:
        lowered = text.lower()
        if "responde en español" in lowered or "mi idioma preferido es español" in lowered:
            return ("language", "español")
        if "responde en ingles" in lowered or "responde en inglés" in lowered:
            return ("language", "inglés")
        if "prefiero respuestas cortas" in lowered:
            return ("response_style", "cortas")
        if "prefiero respuestas detalladas" in lowered:
            return ("response_style", "detalladas")
        return None
