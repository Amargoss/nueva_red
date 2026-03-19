from __future__ import annotations

from assistant.orchestration.execution_context import ExecutionContext
from assistant.authorization.role_models import UserRole

from assistant.supervisor.request_normalizer import RequestNormalizer
from assistant.supervisor.mission_classifier import MissionClassifier
from assistant.supervisor.execution_policy import ExecutionPolicyResolver
from assistant.supervisor.authorization_gate import AuthorizationGate

from assistant.tools.tool_executor import ToolExecutor
from assistant.memory.memory_writer import MemoryWriter
from assistant.response.response_builder import ResponseBuilder
from assistant.response.output_formatter import OutputFormatter


class SupervisorKernel:
    """
    Kernel cognitivo central de AVI.

    Orquesta el flujo completo:
    normalización → clasificación → política → autorización
    → planificación → delegación → ejecución → reflexión
    → herramientas → memoria → respuesta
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
    ) -> None:

        self.normalizer = RequestNormalizer()
        self.classifier = MissionClassifier()
        self.policy_resolver = ExecutionPolicyResolver()
        self.authorization_gate = AuthorizationGate()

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
    ) -> dict:

        # 1. Normalizar request
        context: ExecutionContext = self.normalizer.normalize(
            raw_text=text,
            user_id=user_id,
            user_role=user_role,
            session_id=session_id,
        )

        context.add_audit("supervisor.request_received")

        # 2. Clasificar misión
        self.classifier.classify(context)

        # 3. Resolver política
        self.policy_resolver.resolve(context)

        # 4. Autorización
        self.authorization_gate.check(context)

        if context.authorization_decision and not context.authorization_decision.allowed:
            context.final_response = "Operación no autorizada."

            return {
                "response": context.final_response,
                "blocked": True,
            }

        # 5. Planificación
        if self.planner:
            self.planner.plan(context)

        # 6. Delegación
        if self.delegator:
            self.delegator.delegate(context)

        # 7. Ejecución de agentes
        if self.agent_executor:
            self.agent_executor.execute(context)

        # 8. Reflexión
        if self.reflection_gate:
            self.reflection_gate.review(context)

        # 9. Herramientas
        if self.tool_executor:
            self.tool_executor.execute(context)

        # 10. Construir respuesta
        self.response_builder.build(context)

        # 11. Guardar memoria
        if self.memory_writer:
            self.memory_writer.write(context)

        # 12. Formatear salida
        self.output_formatter.format(context)

        return context.output_envelope
