from __future__ import annotations

from assistant.authorization.permission_models import AuthorizationLevel
from assistant.orchestration.execution_context import (
    ExecutionContext,
    ExecutionPolicy,
    MemoryScope,
    MissionType,
)


class ExecutionPolicyResolver:
    """
    Determines how a mission should be executed.
    """

    def resolve(self, context: ExecutionContext) -> None:

        if context.classification is None:
            raise RuntimeError("Mission must be classified before resolving policy.")

        mission = context.classification.mission_type

        if mission == MissionType.CHAT:

            policy = ExecutionPolicy(
                mission_type=mission,
                selected_agents=["conversation_agent"],
                allowed_tools=[],
                planning_required=False,
                reflection_required=False,
                authorization_level_required=AuthorizationLevel.LEVEL_1,
                memory_scope=MemoryScope.CONVERSATION,
                output_mode="text",
                authorization_reason="Standard conversation",
                authorization_scope="none",
                authorization_reversible="yes",
            )

        elif mission == MissionType.RESEARCH:

            policy = ExecutionPolicy(
                mission_type=mission,
                selected_agents=["research_agent"],
                allowed_tools=["web_search"],
                planning_required=True,
                reflection_required=True,
                authorization_level_required=AuthorizationLevel.LEVEL_1,
                memory_scope=MemoryScope.EPISODIC,
                output_mode="report",
                authorization_reason="Information retrieval",
                authorization_scope="web",
                authorization_reversible="yes",
            )

        elif mission == MissionType.CODING:

            policy = ExecutionPolicy(
                mission_type=mission,
                selected_agents=["coding_agent"],
                allowed_tools=["python_exec"],
                planning_required=True,
                reflection_required=True,
                authorization_level_required=AuthorizationLevel.LEVEL_2,
                memory_scope=MemoryScope.EPISODIC,
                output_mode="code",
                authorization_reason="Code generation",
                authorization_scope="local_runtime",
                authorization_reversible="yes",
            )

        else:

            policy = ExecutionPolicy(
                mission_type=mission,
                selected_agents=["conversation_agent"],
                allowed_tools=[],
                planning_required=False,
                reflection_required=False,
                authorization_level_required=AuthorizationLevel.LEVEL_1,
                memory_scope=MemoryScope.CONVERSATION,
                output_mode="text",
                authorization_reason="Default fallback",
                authorization_scope="none",
                authorization_reversible="yes",
            )

        context.policy = policy
        context.add_audit("execution.policy_resolved")
