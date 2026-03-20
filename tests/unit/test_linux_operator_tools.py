from assistant.authorization.permission_models import ApprovalPolicy, AuthorizationLevel
from assistant.authorization.role_models import UserRole
from assistant.orchestration.execution_context import ToolExecutionRequest
from assistant.security.audit import InMemoryAuditLogger
from assistant.supervisor.execution_policy import ExecutionPolicyResolver
from assistant.supervisor.mission_classifier import MissionClassifier
from assistant.supervisor.request_normalizer import RequestNormalizer
from assistant.supervisor.tool_gate import ToolGate
from assistant.tools.contracts import ToolContract
from assistant.tools.document_tool import DocumentTool
from assistant.tools.filesystem_tool import FilesystemTool
from assistant.tools.linux_policy import LinuxPolicy
from assistant.tools.linux_system_tool import LinuxSystemTool
from assistant.tools.process_tool import ProcessTool
from assistant.tools.tool_executor import ToolExecutor
from assistant.tools.tool_models import ToolRiskLevel
from assistant.tools.tool_registry import ToolRegistry


def build_context(raw_text: str = "inspecciona sistema", *, user_role: UserRole = UserRole.USER, approval_granted: bool = False):
    gate = ToolGate()
    normalizer = RequestNormalizer()
    classifier = MissionClassifier()
    resolver = ExecutionPolicyResolver()
    context = normalizer.normalize(
        raw_text=raw_text,
        user_id="linux-user",
        user_role=user_role,
        session_id="linux-session",
        approval_granted=approval_granted,
    )
    classifier.classify(context)
    resolver.resolve(context)
    context.authorization_decision = type("Decision", (), {"allowed": True})()
    gate.evaluate(context)
    return context


def test_filesystem_tool_allows_safe_root_access(tmp_path):
    safe_root = tmp_path / "workspace"
    safe_root.mkdir()
    file_path = safe_root / "notes.txt"
    file_path.write_text("hola linux")
    tool = FilesystemTool(LinuxPolicy(allowed_roots=(safe_root,)))

    result = tool.read_text({"path": str(file_path)})

    assert result["content"] == "hola linux"


def test_filesystem_tool_blocks_sensitive_path(tmp_path):
    safe_root = tmp_path / "workspace"
    safe_root.mkdir()
    tool = FilesystemTool(LinuxPolicy(allowed_roots=(safe_root,)))

    try:
        tool.read_text({"path": "/etc/shadow"})
    except Exception as exc:
        assert getattr(exc, "code", None) == "linux_path_blocked"
        assert exc.details["risk"] == "high"
    else:
        raise AssertionError("Expected blocked path error")


def test_document_tool_reads_allowed_documents(tmp_path):
    safe_root = tmp_path / "workspace"
    safe_root.mkdir()
    doc_path = safe_root / "runbook.md"
    doc_path.write_text("# Titulo\nLinea 1\nLinea 2")
    tool = DocumentTool(LinuxPolicy(allowed_roots=(safe_root,)))

    result = tool.read_document({"path": str(doc_path)})

    assert result["document_type"] == "md"
    assert result["line_count"] == 3


def test_linux_action_requires_approval():
    registry = ToolRegistry()
    process_tool = ProcessTool()
    registry.register(
        "process_signal",
        process_tool.signal_process,
        input_contract=ToolContract(fields={"pid": int, "signal": int, "dry_run": bool}),
        output_contract=ToolContract(fields={"pid": int, "signal": int, "status": str}),
        risk_level=ToolRiskLevel.HIGH,
        approval_policy=ApprovalPolicy.REQUIRE_OWNER_APPROVAL,
        required_authorization_level=AuthorizationLevel.LEVEL_2,
        audit_payload_fields=("pid", "signal"),
        mutates_state=True,
    )
    executor = ToolExecutor(registry)
    context = build_context(user_role=UserRole.ADMIN, approval_granted=False)
    context.tool_requests = [
        ToolExecutionRequest(
            request_id=context.request.request_id,
            tool_name="process_signal",
            invoked_by="test",
            input_payload={"pid": 222, "signal": 15, "dry_run": True},
            risk_level=3,
            authorization_context={"allowed": True},
        )
    ]
    context.tool_execution_allowed = True

    executor.execute(context)

    assert context.tool_results[0].error_code == "tool_authorization_denied"
    assert context.tool_results[0].metadata["next_step"].startswith("Retry")


def test_linux_tools_return_recoverable_errors(tmp_path):
    safe_root = tmp_path / "workspace"
    safe_root.mkdir()
    registry = ToolRegistry()
    filesystem_tool = FilesystemTool(LinuxPolicy(allowed_roots=(safe_root,)))
    registry.register(
        "filesystem_read",
        filesystem_tool.read_text,
        input_contract=ToolContract(fields={"path": str}),
        output_contract=ToolContract(fields={"path": str, "content": str, "bytes_read": int}),
        risk_level=ToolRiskLevel.LOW,
        approval_policy=ApprovalPolicy.AUTO_APPROVE,
        audit_payload_fields=("path",),
    )
    executor = ToolExecutor(registry)
    context = build_context()
    context.tool_requests = [
        ToolExecutionRequest(
            request_id=context.request.request_id,
            tool_name="filesystem_read",
            invoked_by="test",
            input_payload={"path": str(safe_root / "missing.txt")},
            risk_level=1,
            authorization_context={"allowed": True},
        )
    ]
    context.tool_execution_allowed = True

    executor.execute(context)

    assert context.tool_results[0].error_code == "linux_file_missing"
    assert context.tool_results[0].metadata["suggestion"]
    assert context.tool_results[0].metadata["next_step"]


def test_linux_tool_emits_complete_audit():
    registry = ToolRegistry()
    system_tool = LinuxSystemTool()
    registry.register(
        "linux_system_inspect",
        system_tool.inspect_system,
        input_contract=ToolContract(fields={}),
        output_contract=ToolContract(fields={"hostname": str, "platform": str, "kernel": str, "user": str, "cwd": str, "loadavg": list}),
        risk_level=ToolRiskLevel.LOW,
        approval_policy=ApprovalPolicy.AUTO_APPROVE,
        audit_payload_fields=("hostname",),
    )
    audit_logger = InMemoryAuditLogger()
    executor = ToolExecutor(registry, audit_logger=audit_logger)
    context = build_context()
    context.tool_requests = [
        ToolExecutionRequest(
            request_id=context.request.request_id,
            tool_name="linux_system_inspect",
            invoked_by="test",
            input_payload={},
            risk_level=1,
            authorization_context={"allowed": True},
        )
    ]
    context.tool_execution_allowed = True

    executor.execute(context)

    assert len(audit_logger.events) == 1
    assert audit_logger.events[0]["action"] == "tool.linux_system_inspect"
    assert audit_logger.events[0]["status"] == "success"
    assert "hostname" in audit_logger.events[0]["details"]
