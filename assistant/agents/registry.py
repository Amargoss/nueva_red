from __future__ import annotations

from assistant.agents.coding_agent import CodingAgent
from assistant.agents.contracts import AgentCapability, AgentWorker
from assistant.agents.conversation_agent import ConversationAgent
from assistant.agents.linux_operator_agent import LinuxOperatorAgent
from assistant.agents.research_agent import ResearchAgent


def build_default_agent_registry() -> dict[str, AgentWorker]:
    return {
        "conversation_agent": ConversationAgent(),
        "research_agent": ResearchAgent(),
        "coding_agent": CodingAgent(),
        "linux_operator_agent": LinuxOperatorAgent(),
    }


def build_capability_catalog(agent_registry: dict[str, AgentWorker] | None = None) -> dict[str, tuple[AgentCapability, ...]]:
    registry = agent_registry or build_default_agent_registry()
    return {
        agent_id: tuple(worker.capabilities)
        for agent_id, worker in registry.items()
    }
