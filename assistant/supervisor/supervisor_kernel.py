from __future__ import annotations

from assistant.authorization.role_models import UserRole
from assistant.memory.memory_reader import MemoryReader
from assistant.memory.memory_writer import MemoryWriter
from assistant.orchestration.execution_context import ExecutionContext
from assistant.response.output_formatter import OutputFormatter
from assistant.response.response_builder import ResponseBuilder
from assistant.supervisor.authorization_gate import AuthorizationGate
from assistant.supervisor.execution_policy import ExecutionPolicyResolver
from assistant.supervisor.memory_gate import MemoryGate
from assistant.supervisor.mission_classifier import MissionClassifier
from assistant.supervisor.request_normalizer import RequestNormalizer
from assistant.supervisor.result_assembler import ResultAssembler
from assistant.supervisor.tool_gate import ToolGate
from assistant.supervisor.verification_gate import VerificationGate
from assistant.tools.tool_executor import ToolExecutor


class SupervisorKernel:
    """
    Executive kernel of AVI.

    Orchestrates:
    normalization -> classification -> policy -> authorization -> memory retrieval
    -> planning -> delegation -> agent execution -> reflection -> tool gating/execution
    -> memory decision -> response assembly -> formatting.
    """

    def __init__(
        self,
        tool_executor: ToolExecutor,
        planner,
        delegator,
        agent_executor,
        reflection_gate,
        memory_writer: MemoryWriter,
        response_builder: ResponseBuilder,
        output_formatter: OutputFormatter,
        *,
        memory_gate: MemoryGate | None = None,
        tool_gate: ToolGate | None = None,
        result_assembler: ResultAssembler | None = None,
        memory_reader: MemoryReader | None = None,
        verification_gate: VerificationGate | None = None,
    ) -> None:
        self.normalizer = RequestNormalizer()
        self.classifier = MissionClassifier()
        self.policy_resolver = ExecutionPolicyResolver()
        self.authorization_gate = AuthorizationGate()
        self.memory_gate = memory_gate or MemoryGate()
        self.tool_gate = tool_gate or ToolGate()
        self.result_assembler = result_assembler or ResultAssembler()
        self.memory_reader = memory_reader or MemoryReader()
        self.verification_gate = verification_gate or VerificationGate()

        self.planner = planner
        self.delegator = delegator
        self.agent_executor = agent_executor
        self.reflection_gate = reflection_gate
        self.tool_executor = tool_executor
        self.memory_writer = memory_writer
        self.response_builder = response_builder
        self.output_formatter = output_formatter

    def process(
        self,
        text: str,
        *,
        user_id: str = "default-user",
        user_role: UserRole = UserRole.USER,
        session_id: str = "default-session",
        source: str = "text",
        approval_granted: bool = False,
    ) -> dict:
        context: ExecutionContext = self.normalizer.normalize(
            raw_text=text,
            user_id=user_id,
            user_role=user_role,
            session_id=session_id,
            source=source,
            approval_granted=approval_granted,
        )
        context.add_audit("supervisor.request_received", session_id=session_id)

        self.classifier.classify(context)
        self.policy_resolver.resolve(context)
        self.authorization_gate.evaluate(context)

        if context.authorization_decision and not context.authorization_decision.allowed:
            context.final_response = context.authorization_decision.reason
            self.output_formatter.format(context)
            return context.output_envelope or {}

        if self.memory_reader is not None:
            self.memory_reader.hydrate(context)

        if self.planner is not None:
            planner_method = getattr(self.planner, "build_plan", None) or getattr(self.planner, "plan", None)
            if planner_method is not None:
                planner_method(context)

        if self.delegator is not None:
            self.delegator.delegate(context)

        if self.agent_executor is not None:
            self.agent_executor.execute(context)

        if self.planner is not None and hasattr(self.planner, "replan_if_needed"):
            replanned = self.planner.replan_if_needed(context)
            if replanned and self.delegator is not None and self.agent_executor is not None:
                self.delegator.delegate(context)
                self.agent_executor.execute(context)

        if self.reflection_gate is not None:
            self.reflection_gate.review(context)

        if self.verification_gate is not None:
            self.verification_gate.verify(context)

        if self.planner is not None and hasattr(self.planner, "record_execution_outcome"):
            self.planner.record_execution_outcome(context)

        self.tool_gate.evaluate(context)
        if self.tool_executor is not None:
            self.tool_executor.execute(context)

        self.memory_gate.evaluate(context)
        self.result_assembler.assemble(context)
        self.response_builder.build(context)

        if self.memory_writer is not None:
            self.memory_writer.write(context)

        self.output_formatter.format(context)
        return context.output_envelope or {}
