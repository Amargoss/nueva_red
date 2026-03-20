from assistant.authorization.permission_models import ApprovalPolicy
from assistant.memory.conversation_memory import ConversationMemory
from assistant.memory.episodic_memory import EpisodicMemory
from assistant.memory.memory_reader import MemoryReader
from assistant.memory.memory_writer import MemoryWriter
from assistant.memory.profile_memory import ProfileMemory
from assistant.memory.strategic_memory import StrategicMemory
from assistant.persistence.json_store import JsonStore
from assistant.persistence.sqlite_store import SQLiteStore
from assistant.security.audit import InMemoryAuditLogger
from assistant.tools.contracts import ToolContract
from assistant.tools.linux_toolkit import register_linux_tools
from assistant.tools.tool_models import ToolRiskLevel
from assistant.response.output_formatter import OutputFormatter
from assistant.response.response_builder import ResponseBuilder
from assistant.supervisor.agent_executor import AgentExecutor
from assistant.supervisor.planner import MissionPlanner
from assistant.supervisor.reflection_gate import ReflectionGate
from assistant.supervisor.supervisor_kernel import SupervisorKernel
from assistant.supervisor.task_delegator import TaskDelegator
from assistant.tools.tool_executor import ToolExecutor
from assistant.tools.tool_registry import ToolRegistry


def dummy_tool(payload: dict) -> dict:
    return {"answer": f"tool processed: {payload['text']}"}


class FailFirstAgentExecutor(AgentExecutor):
    def __init__(self) -> None:
        super().__init__()
        self.calls = 0

    def execute(self, context) -> None:
        self.calls += 1
        if self.calls == 1 and context.agent_tasks:
            context.agent_tasks[0].metadata["force_fail"] = True
        super().execute(context)


def build_memory_components(tmp_path):
    conversation_memory = ConversationMemory(store=JsonStore(tmp_path / "conversation.json"))
    profile_memory = ProfileMemory(JsonStore(tmp_path / "profile.json"))
    episodic_memory = EpisodicMemory(SQLiteStore(tmp_path / "memory.db", "episodic"))
    strategic_memory = StrategicMemory(SQLiteStore(tmp_path / "memory.db", "strategic"))
    return conversation_memory, profile_memory, episodic_memory, strategic_memory


def build_kernel(tmp_path, *, audit_logger=None, allowed_roots=None, allowed_log_roots=None) -> SupervisorKernel:
    registry = ToolRegistry()
    registry.register(
        "web_search",
        dummy_tool,
        input_contract=ToolContract(fields={"text": str}),
        output_contract=ToolContract(fields={"answer": str}),
        risk_level=ToolRiskLevel.LOW,
        approval_policy=ApprovalPolicy.AUTO_APPROVE,
        audit_payload_fields=("text",),
    )
    if allowed_roots is not None:
        register_linux_tools(
            registry,
            allowed_roots=allowed_roots,
            allowed_log_roots=allowed_log_roots or (),
            approved_services=("ssh.service",),
        )
    conversation_memory, profile_memory, episodic_memory, strategic_memory = build_memory_components(tmp_path)
    memory_writer = MemoryWriter(
        conversation_memory=conversation_memory,
        profile_memory=profile_memory,
        episodic_memory=episodic_memory,
        strategic_memory=strategic_memory,
    )
    memory_reader = MemoryReader(
        conversation_memory=conversation_memory,
        profile_memory=profile_memory,
        episodic_memory=episodic_memory,
        strategic_memory=strategic_memory,
    )
    return SupervisorKernel(
        tool_executor=ToolExecutor(registry, audit_logger=audit_logger),
        planner=MissionPlanner(),
        delegator=TaskDelegator(),
        agent_executor=AgentExecutor(),
        reflection_gate=ReflectionGate(),
        memory_writer=memory_writer,
        memory_reader=memory_reader,
        response_builder=ResponseBuilder(),
        output_formatter=OutputFormatter(),
    )


def test_supervisor_kernel_processes_request_end_to_end(tmp_path) -> None:
    kernel = build_kernel(tmp_path)

    result = kernel.process("buscar clima en medellin")

    assert "response" in result
    assert "audit" in result
    assert "agent_results" in result
    assert "assembled_result" in result
    assert "tool_results" in result
    assert any(entry["event"] == "mission.classified" for entry in result["audit_entries"])
    assert any(item["tool_name"] == "web_search" for item in result["tool_results"])
    assert any(agent_result["agent_id"] == "research_agent" for agent_result in result["agent_results"])
    assert any(agent_result["agent_id"] == "conversation_agent" for agent_result in result["agent_results"])
    assert result["assembled_result"]["summary"]["successful_agents"]


def test_supervisor_kernel_uses_profile_memory_for_continuity(tmp_path) -> None:
    kernel = build_kernel(tmp_path)

    kernel.process("prefiero respuestas cortas", user_id="u-1")
    result = kernel.process("recuerda mis preferencias antes de responder", user_id="u-1")

    assert "Preferencias recordadas" in result["response"]
    assert "response_style=cortas" in result["response"]
    assert any(entry["event"] == "memory.retrieved" for entry in result["audit_entries"])


def test_supervisor_kernel_routes_allowed_log_reads_end_to_end(tmp_path) -> None:
    workspace = tmp_path / "workspace"
    logs = tmp_path / "logs"
    workspace.mkdir()
    logs.mkdir()
    log_file = logs / "app.log"
    log_file.write_text("linea 1\nlinea 2\nlinea 3\nlinea 4")
    audit_logger = InMemoryAuditLogger()
    kernel = build_kernel(
        tmp_path,
        audit_logger=audit_logger,
        allowed_roots=(workspace,),
        allowed_log_roots=(logs,),
    )

    result = kernel.process(f"lee el log {log_file}")

    assert any(item["tool_name"] == "linux_log_read" and item["success"] for item in result["tool_results"])
    assert "linux_log_read: path=" in result["response"]
    assert str(log_file) in result["response"]
    assert any(entry["event"] == "tools.gate_resolved" for entry in result["audit_entries"])
    assert len(audit_logger.events) == 1
    assert audit_logger.events[0]["action"] == "tool.linux_log_read"
    assert audit_logger.events[0]["details"]["path"] == str(log_file)


def test_supervisor_kernel_replans_after_failure_and_still_verifies(tmp_path) -> None:
    registry = ToolRegistry()
    registry.register(
        "web_search",
        dummy_tool,
        input_contract=ToolContract(fields={"text": str}),
        output_contract=ToolContract(fields={"answer": str}),
        risk_level=ToolRiskLevel.LOW,
        approval_policy=ApprovalPolicy.AUTO_APPROVE,
        audit_payload_fields=("text",),
    )
    conversation_memory, profile_memory, episodic_memory, strategic_memory = build_memory_components(tmp_path)
    memory_writer = MemoryWriter(
        conversation_memory=conversation_memory,
        profile_memory=profile_memory,
        episodic_memory=episodic_memory,
        strategic_memory=strategic_memory,
    )
    memory_reader = MemoryReader(
        conversation_memory=conversation_memory,
        profile_memory=profile_memory,
        episodic_memory=episodic_memory,
        strategic_memory=strategic_memory,
    )
    kernel = SupervisorKernel(
        tool_executor=ToolExecutor(registry),
        planner=MissionPlanner(),
        delegator=TaskDelegator(),
        agent_executor=FailFirstAgentExecutor(),
        reflection_gate=ReflectionGate(),
        memory_writer=memory_writer,
        memory_reader=memory_reader,
        response_builder=ResponseBuilder(),
        output_formatter=OutputFormatter(),
    )

    result = kernel.process("buscar clima en medellin")

    assert any(entry["event"] == "planner.replanned" for entry in result["audit_entries"])
    verification_events = [entry for entry in result["audit_entries"] if entry["event"] == "verification.completed"]
    assert verification_events
    assert verification_events[-1]["details"]["passed"] is True
