from __future__ import annotations

from assistant.authorization.permission_models import AuthorizationLevel
from assistant.orchestration.execution_context import (
    ExecutionContext,
    ExecutionPolicyDecision,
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
        entities = context.classification.entities
        linux_tool_name = entities.get("tool_name")

        if mission == MissionType.CHAT:
            policy = ExecutionPolicyDecision(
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
            policy = ExecutionPolicyDecision(
                mission_type=mission,
                selected_agents=["research_agent", "conversation_agent"],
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
            policy = ExecutionPolicyDecision(
                mission_type=mission,
                selected_agents=["coding_agent", "conversation_agent"],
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
        elif mission in {MissionType.TOOL_USE, MissionType.SYSTEM_MODIFICATION} and linux_tool_name:
            auth_level, output_mode = self._linux_tool_policy(str(linux_tool_name))
            policy = ExecutionPolicyDecision(
                mission_type=mission,
                selected_agents=["linux_operator_agent", "conversation_agent"],
                allowed_tools=[str(linux_tool_name)],
                planning_required=False,
                reflection_required=False,
                authorization_level_required=auth_level,
                memory_scope=MemoryScope.NONE,
                output_mode=output_mode,
                authorization_reason="Linux local operator request",
                authorization_scope="linux_local",
                authorization_reversible="no" if mission == MissionType.SYSTEM_MODIFICATION else "yes",
            )
        else:
            policy = ExecutionPolicyDecision(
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
        context.requires_confirmation = policy.authorization_level_required == AuthorizationLevel.LEVEL_2
        context.requires_approval = policy.authorization_level_required == AuthorizationLevel.LEVEL_3
        context.add_audit(
            "execution.policy_resolved",
            planning_required=policy.planning_required,
            reflection_required=policy.reflection_required,
            allowed_tools=list(policy.allowed_tools),
        )

    def _linux_tool_policy(self, tool_name: str) -> tuple[AuthorizationLevel, str]:
        if tool_name == "process_signal":
            return AuthorizationLevel.LEVEL_3, "system_action"
        if tool_name == "service_inspect":
            return AuthorizationLevel.LEVEL_2, "system_status"
        if tool_name == "linux_log_read":
            return AuthorizationLevel.LEVEL_1, "log"
        return AuthorizationLevel.LEVEL_1, "system_status"
