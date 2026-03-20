from assistant.authorization.role_models import UserRole
from assistant.memory.conversation_memory import ConversationMemory
from assistant.memory.episodic_memory import EpisodicMemory
from assistant.memory.memory_policy import MemoryPolicy
from assistant.memory.memory_writer import MemoryWriter
from assistant.memory.profile_memory import ProfileMemory
from assistant.memory.strategic_memory import StrategicMemory
from assistant.persistence.json_store import JsonStore
from assistant.persistence.sqlite_store import SQLiteStore
from assistant.supervisor.execution_policy import ExecutionPolicyResolver
from assistant.supervisor.memory_gate import MemoryGate
from assistant.supervisor.mission_classifier import MissionClassifier
from assistant.supervisor.request_normalizer import RequestNormalizer


def build_context(raw_text: str = "buscar clima"):
    gate = MemoryGate()
    normalizer = RequestNormalizer()
    classifier = MissionClassifier()
    resolver = ExecutionPolicyResolver()

    context = normalizer.normalize(
        raw_text=raw_text,
        user_id="test",
        user_role=UserRole.USER,
        session_id="s1",
    )
    classifier.classify(context)
    resolver.resolve(context)
    gate.evaluate(context)
    context.final_response = "respuesta útil"
    return context


def test_memory_writer_promotes_persistent_records(tmp_path) -> None:
    writer = MemoryWriter(
        conversation_memory=ConversationMemory(store=JsonStore(tmp_path / "conversation.json")),
        profile_memory=ProfileMemory(JsonStore(tmp_path / "profile.json")),
        episodic_memory=EpisodicMemory(SQLiteStore(tmp_path / "memory.db", "episodic")),
        strategic_memory=StrategicMemory(SQLiteStore(tmp_path / "memory.db", "strategic")),
        policy=MemoryPolicy(utility_threshold=0.1),
    )
    context = build_context("investiga el clima y usa web_search")
    context.tool_results = [type("ToolResult", (), {"success": True, "tool_name": "web_search", "result": {"temp": 20}})()]

    writer.write(context)

    assert context.memory_update is not None
    assert any(record["memory_kind"] == "strategic" for record in context.memory_update.records)
    assert writer.strategic_memory.history()


def test_memory_writer_promotes_profile_preferences(tmp_path) -> None:
    profile_memory = ProfileMemory(JsonStore(tmp_path / "profile.json"))
    writer = MemoryWriter(
        conversation_memory=ConversationMemory(store=JsonStore(tmp_path / "conversation.json")),
        profile_memory=profile_memory,
        episodic_memory=EpisodicMemory(SQLiteStore(tmp_path / "memory.db", "episodic")),
        strategic_memory=StrategicMemory(SQLiteStore(tmp_path / "memory.db", "strategic")),
        policy=MemoryPolicy(utility_threshold=0.1),
    )
    context = build_context("prefiero respuestas cortas")

    writer.write(context)

    preferences = profile_memory.get_preferences(user_id="test")
    assert preferences[-1]["content"]["key"] == "response_style"
    assert preferences[-1]["content"]["value"] == "cortas"


def test_memory_writer_respects_supervisor_write_decision(tmp_path) -> None:
    writer = MemoryWriter(
        conversation_memory=ConversationMemory(store=JsonStore(tmp_path / "conversation.json")),
        episodic_memory=EpisodicMemory(SQLiteStore(tmp_path / "memory.db", "episodic")),
        strategic_memory=StrategicMemory(SQLiteStore(tmp_path / "memory.db", "strategic")),
    )
    context = build_context("hola")
    context.memory_write_allowed = False

    writer.write(context)

    assert context.memory_update is None
    assert writer.episodic_memory.recent() == []
