import pytest

from assistant.authorization.permission_models import ApprovalPolicy, AuthorizationLevel
from assistant.tools.contracts import ToolContract
from assistant.tools.tool_models import ToolRiskLevel
from assistant.tools.tool_registry import ToolRegistry


def test_tool_registry_registers_declarative_contracts() -> None:
    registry = ToolRegistry()

    definition = registry.register(
        "web_search",
        lambda payload: {"answer": payload["text"]},
        description="Searches the web.",
        input_contract=ToolContract(fields={"text": str}),
        output_contract=ToolContract(fields={"answer": str}),
        risk_level=ToolRiskLevel.MEDIUM,
        approval_policy=ApprovalPolicy.AUTO_APPROVE,
        required_authorization_level=AuthorizationLevel.LEVEL_2,
        audit_payload_fields=("text",),
    )

    assert definition.name == "web_search"
    assert definition.input_contract.fields == {"text": str}
    assert definition.output_contract.fields == {"answer": str}
    assert definition.risk_level == ToolRiskLevel.MEDIUM


def test_tool_registry_rejects_missing_output_contract() -> None:
    registry = ToolRegistry()

    with pytest.raises(ValueError, match="output contract"):
        registry.register(
            "web_search",
            lambda payload: {"answer": payload["text"]},
            input_contract=ToolContract(fields={"text": str}),
            output_contract=None,
            risk_level=ToolRiskLevel.LOW,
            approval_policy=ApprovalPolicy.AUTO_APPROVE,
            audit_payload_fields=("text",),
        )


def test_tool_registry_rejects_missing_audit_payload_fields() -> None:
    registry = ToolRegistry()

    with pytest.raises(ValueError, match="audit payload"):
        registry.register(
            "web_search",
            lambda payload: {"answer": payload["text"]},
            input_contract=ToolContract(fields={"text": str}),
            output_contract=ToolContract(fields={"answer": str}),
            risk_level=ToolRiskLevel.LOW,
            approval_policy=ApprovalPolicy.AUTO_APPROVE,
            audit_payload_fields=(),
        )


def test_tool_registry_rejects_stateful_tool_with_weak_classification() -> None:
    registry = ToolRegistry()

    with pytest.raises(ValueError, match="authorization level 2 or 3"):
        registry.register(
            "device_mutation",
            lambda payload: {"status": "ok"},
            input_contract=ToolContract(fields={"device_id": str}),
            output_contract=ToolContract(fields={"status": str}),
            risk_level=ToolRiskLevel.LOW,
            approval_policy=ApprovalPolicy.REQUIRE_OWNER_APPROVAL,
            required_authorization_level=AuthorizationLevel.LEVEL_1,
            audit_payload_fields=("device_id",),
            mutates_state=True,
        )


def test_tool_registry_rejects_stateful_tool_with_lax_approval_policy() -> None:
    registry = ToolRegistry()

    with pytest.raises(ValueError, match="auto-approve"):
        registry.register(
            "device_mutation",
            lambda payload: {"status": "ok"},
            input_contract=ToolContract(fields={"device_id": str}),
            output_contract=ToolContract(fields={"status": str}),
            risk_level=ToolRiskLevel.HIGH,
            approval_policy=ApprovalPolicy.AUTO_APPROVE,
            required_authorization_level=AuthorizationLevel.LEVEL_3,
            audit_payload_fields=("device_id",),
            mutates_state=True,
        )
