from __future__ import annotations

from pathlib import Path

from assistant.authorization.permission_models import ApprovalPolicy, AuthorizationLevel
from assistant.tools.contracts import ToolContract
from assistant.tools.document_tool import DocumentTool
from assistant.tools.filesystem_tool import FilesystemTool
from assistant.tools.linux_policy import LinuxPolicy
from assistant.tools.linux_system_tool import LinuxSystemTool
from assistant.tools.network_diagnostic_tool import NetworkDiagnosticTool
from assistant.tools.process_tool import ProcessTool
from assistant.tools.tool_models import ToolRiskLevel
from assistant.tools.tool_registry import ToolRegistry


def register_linux_tools(
    registry: ToolRegistry,
    *,
    allowed_roots: tuple[str | Path, ...],
    allowed_log_roots: tuple[str | Path, ...] = (),
    approved_services: tuple[str, ...] = (),
) -> LinuxPolicy:
    policy = LinuxPolicy(
        allowed_roots=tuple(Path(root).resolve() for root in allowed_roots),
        allowed_log_roots=tuple(Path(root).resolve() for root in allowed_log_roots),
    )
    filesystem_tool = FilesystemTool(policy)
    document_tool = DocumentTool(policy)
    process_tool = ProcessTool(approved_services=approved_services)
    system_tool = LinuxSystemTool()
    network_tool = NetworkDiagnosticTool()

    registry.register(
        "linux_system_inspect",
        system_tool.inspect_system,
        input_contract=ToolContract(fields={}),
        output_contract=ToolContract(fields={"hostname": str, "platform": str, "kernel": str, "user": str, "cwd": str, "loadavg": list}),
        risk_level=ToolRiskLevel.LOW,
        approval_policy=ApprovalPolicy.AUTO_APPROVE,
        audit_payload_fields=("hostname",),
    )
    registry.register(
        "filesystem_read",
        filesystem_tool.read_text,
        input_contract=ToolContract(fields={"path": str, "max_bytes": int}),
        output_contract=ToolContract(fields={"path": str, "content": str, "bytes_read": int}),
        risk_level=ToolRiskLevel.LOW,
        approval_policy=ApprovalPolicy.AUTO_APPROVE,
        audit_payload_fields=("path",),
    )
    registry.register(
        "document_read",
        document_tool.read_document,
        input_contract=ToolContract(fields={"path": str, "max_bytes": int}),
        output_contract=ToolContract(fields={"path": str, "content": str, "line_count": int, "document_type": str}),
        risk_level=ToolRiskLevel.LOW,
        approval_policy=ApprovalPolicy.AUTO_APPROVE,
        audit_payload_fields=("path",),
    )
    registry.register(
        "linux_log_read",
        document_tool.read_log,
        input_contract=ToolContract(fields={"path": str, "max_bytes": int}),
        output_contract=ToolContract(fields={"path": str, "content": str, "line_count": int, "document_type": str}),
        risk_level=ToolRiskLevel.LOW,
        approval_policy=ApprovalPolicy.AUTO_APPROVE,
        audit_payload_fields=("path",),
    )
    registry.register(
        "process_list",
        process_tool.list_processes,
        input_contract=ToolContract(fields={"limit": int}),
        output_contract=ToolContract(fields={"processes": list}),
        risk_level=ToolRiskLevel.LOW,
        approval_policy=ApprovalPolicy.AUTO_APPROVE,
        audit_payload_fields=("limit",),
    )
    registry.register(
        "service_inspect",
        process_tool.inspect_service,
        input_contract=ToolContract(fields={"service_name": str}),
        output_contract=ToolContract(fields={"service_name": str, "details": dict}),
        risk_level=ToolRiskLevel.MEDIUM,
        approval_policy=ApprovalPolicy.AUTO_APPROVE,
        required_authorization_level=AuthorizationLevel.LEVEL_2,
        audit_payload_fields=("service_name",),
    )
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
    registry.register(
        "network_host_inspect",
        network_tool.inspect_host,
        input_contract=ToolContract(fields={"host": str}),
        output_contract=ToolContract(fields={"host": str, "addresses": list}),
        risk_level=ToolRiskLevel.LOW,
        approval_policy=ApprovalPolicy.AUTO_APPROVE,
        audit_payload_fields=("host",),
    )
    return policy
