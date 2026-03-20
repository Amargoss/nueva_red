from assistant.authorization.permission_models import ApprovalPolicy
from assistant.tools.contracts import ToolContract
from assistant.tools.tool_models import ToolRiskLevel
from assistant.core.pipeline_service import PipelineService
from assistant.memory.memory_writer import MemoryWriter
from assistant.response.output_formatter import OutputFormatter
from assistant.response.response_builder import ResponseBuilder
from assistant.supervisor.agent_executor import AgentExecutor
from assistant.supervisor.planner import MissionPlanner
from assistant.supervisor.reflection_gate import ReflectionGate
from assistant.supervisor.supervisor_kernel import SupervisorKernel
from assistant.supervisor.task_delegator import TaskDelegator
from assistant.tools.tool_executor import ToolExecutor
from assistant.tools.tool_registry import ToolRegistry


class MockSTT:
    def transcribe(self, audio):
        return "buscar clima"


class ConversationSTT:
    def transcribe(self, audio):
        return "hola avi"


class MockTTS:
    def synthesize(self, text):
        return b"audio-bytes"


def build_supervisor_kernel() -> SupervisorKernel:
    registry = ToolRegistry()
    registry.register(
        "web_search",
        lambda payload: {"answer": f"search:{payload['text']}"},
        input_contract=ToolContract(fields={"text": str}),
        output_contract=ToolContract(fields={"answer": str}),
        risk_level=ToolRiskLevel.LOW,
        approval_policy=ApprovalPolicy.AUTO_APPROVE,
        audit_payload_fields=("text",),
    )
    return SupervisorKernel(
        tool_executor=ToolExecutor(registry),
        planner=MissionPlanner(),
        delegator=TaskDelegator(),
        agent_executor=AgentExecutor(),
        reflection_gate=ReflectionGate(),
        memory_writer=MemoryWriter(),
        response_builder=ResponseBuilder(),
        output_formatter=OutputFormatter(),
    )


def test_pipeline_service_runs_supervisor_flow():
    pipeline = PipelineService(
        stt_provider=MockSTT(),
        intent_detector=None,
        planner=None,
        action_service=None,
        reflection_engine=None,
        tts_provider=MockTTS(),
        supervisor_kernel=build_supervisor_kernel(),
    )

    result = pipeline.handle_audio(b"audio", "light-kitchen-01")

    assert result["intent"] == "supervisor"
    assert result["response_text"]
    assert result["audio_response"] == b"audio-bytes"


def test_pipeline_service_conversation_uses_supervisor_without_legacy_path():
    pipeline = PipelineService(
        stt_provider=ConversationSTT(),
        intent_detector=None,
        planner=None,
        action_service=None,
        reflection_engine=None,
        tts_provider=MockTTS(),
        supervisor_kernel=build_supervisor_kernel(),
    )

    result = pipeline.handle_audio(b"audio", "light-kitchen-01")

    assert result["intent"] == "supervisor"
    assert result["response_text"] is not None
