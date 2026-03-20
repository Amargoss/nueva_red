from assistant.authorization.permission_models import ApprovalPolicy, AuthorizationLevel
from assistant.authorization.role_models import UserRole
from assistant.orchestration.execution_context import ToolExecutionRequest
from assistant.security.audit import InMemoryAuditLogger
from assistant.supervisor.execution_policy import ExecutionPolicyResolver
from assistant.supervisor.mission_classifier import MissionClassifier
from assistant.supervisor.request_normalizer import RequestNormalizer
from assistant.supervisor.tool_gate import ToolGate
from assistant.tools.contracts import ToolContract
from assistant.tools.tool_executor import ToolExecutor
from assistant.tools.tool_models import ToolRiskLevel
from assistant.tools.tool_registry import ToolRegistry


def dummy_tool(payload):
    text = payload["text"]
    return {"answer": f"processed {text}"}


def explode_tool(payload):
    raise RuntimeError(f"boom for {payload['text']}")


def build_context(*, user_role: UserRole = UserRole.USER, approval_granted: bool = False):
    gate = ToolGate()
    normalizer = RequestNormalizer()
    classifier = MissionClassifier()
    resolver = ExecutionPolicyResolver()

    context = normalizer.normalize(
        raw_text="buscar clima",
        user_id="test",
        user_role=user_role,
        session_id="s1",
        approval_granted=approval_granted,
    )
    classifier.classify(context)
    resolver.resolve(context)
    context.authorization_decision = type("Decision", (), {"allowed": True})()
    gate.evaluate(context)
    return context


def test_tool_execution() -> None:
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

    executor = ToolExecutor(registry, audit_logger=InMemoryAuditLogger())
    context = build_context()
    executor.execute(context)

    assert context.output_envelope is not None
    assert context.tool_results[0].tool_name == "web_search"
    assert context.tool_results[0].success is True
    assert context.tool_results[0].result == {"answer": "processed buscar clima"}


def test_tool_executor_rejects_unregistered_tool() -> None:
    executor = ToolExecutor(ToolRegistry())
    context = build_context()
    context.tool_requests = [
        ToolExecutionRequest(
            request_id=context.request.request_id,
            tool_name="missing_tool",
            invoked_by="test",
            input_payload={"text": "buscar clima"},
            risk_level=1,
            authorization_context={"allowed": True},
        )
    ]
    context.tool_execution_allowed = True

    executor.execute(context)

    assert context.tool_results[0].success is False
    assert context.tool_results[0].error_code == "tool_not_registered"


def test_tool_executor_rejects_invalid_input() -> None:
    registry = ToolRegistry()
    registry.register(
        "web_search",
        dummy_tool,
        input_contract=ToolContract(fields={"query": str}),
        output_contract=ToolContract(fields={"answer": str}),
        risk_level=ToolRiskLevel.LOW,
        approval_policy=ApprovalPolicy.AUTO_APPROVE,
        audit_payload_fields=("query",),
    )
    executor = ToolExecutor(registry)
    context = build_context()

    executor.execute(context)

    assert context.tool_results[0].success is False
    assert context.tool_results[0].error_code == "tool_input_invalid"
    assert context.tool_results[0].metadata["issues"][0]["field"] == "query"


def test_tool_executor_reports_structured_errors() -> None:
    registry = ToolRegistry()
    registry.register(
        "web_search",
        explode_tool,
        input_contract=ToolContract(fields={"text": str}),
        output_contract=ToolContract(fields={"answer": str}),
        risk_level=ToolRiskLevel.LOW,
        approval_policy=ApprovalPolicy.AUTO_APPROVE,
        audit_payload_fields=("text",),
    )
    executor = ToolExecutor(registry)
    context = build_context()

    executor.execute(context)

    assert context.tool_results[0].success is False
    assert context.tool_results[0].error_code == "tool_execution_failed"
    assert context.tool_results[0].metadata["exception_type"] == "RuntimeError"


def test_tool_executor_requires_owner_approval_for_sensitive_tool() -> None:
    registry = ToolRegistry()
    registry.register(
        "python_exec",
        dummy_tool,
        input_contract=ToolContract(fields={"text": str}),
        output_contract=ToolContract(fields={"answer": str}),
        risk_level=ToolRiskLevel.HIGH,
        approval_policy=ApprovalPolicy.REQUIRE_OWNER_APPROVAL,
        required_authorization_level=AuthorizationLevel.LEVEL_2,
        audit_payload_fields=("text",),
        mutates_state=True,
    )
    executor = ToolExecutor(registry)
    context = build_context(user_role=UserRole.ADMIN, approval_granted=False)
    context.tool_requests = [
        ToolExecutionRequest(
            request_id=context.request.request_id,
            tool_name="python_exec",
            invoked_by="test",
            input_payload={"text": "rm -rf"},
            risk_level=3,
            authorization_context={"allowed": True},
        )
    ]
    context.tool_execution_allowed = True

    executor.execute(context)

    assert context.tool_results[0].success is False
    assert context.tool_results[0].error_code == "tool_authorization_denied"
    assert "admin owner" in context.tool_results[0].error_message.lower()


def test_tool_executor_generates_audit_records() -> None:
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
    audit_logger = InMemoryAuditLogger()
    executor = ToolExecutor(registry, audit_logger=audit_logger)
    context = build_context()

    executor.execute(context)

    assert len(audit_logger.events) == 1
    assert audit_logger.events[0]["action"] == "tool.web_search"
    assert audit_logger.events[0]["status"] == "success"
    assert audit_logger.events[0]["details"]["text"] == "buscar clima"
