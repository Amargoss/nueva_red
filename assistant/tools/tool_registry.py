from __future__ import annotations

from typing import Callable

from assistant.authorization.permission_models import ApprovalPolicy, AuthorizationLevel
from assistant.tools.contracts import ToolContract
from assistant.tools.risk_classifier import ToolRiskClassifier
from assistant.tools.tool_models import ToolDefinition, ToolRiskLevel


class ToolRegistry:
    """
    Central declarative registry for all executable tools.

    Every tool must be registered with an explicit contract. Silent defaults are
    intentionally rejected so new tools cannot bypass the control plane.
    """

    def __init__(self) -> None:
        self._tools: dict[str, ToolDefinition] = {}
        self._risk_classifier = ToolRiskClassifier()

    def register(
        self,
        name: str,
        tool: Callable,
        *,
        description: str = "",
        input_contract: ToolContract,
        output_contract: ToolContract,
        risk_level: ToolRiskLevel,
        approval_policy: ApprovalPolicy,
        required_authorization_level: AuthorizationLevel | None = None,
        audit_payload_fields: tuple[str, ...],
        mutates_state: bool = False,
    ) -> ToolDefinition:
        if name in self._tools:
            raise ValueError(f"Tool already registered: {name}")

        resolved_authorization_level = required_authorization_level
        if resolved_authorization_level is None:
            resolved_authorization_level = self._risk_classifier.authorization_level_for(risk_level)

        definition = ToolDefinition(
            name=name,
            handler=tool,
            description=description or f"Tool `{name}`",
            input_contract=input_contract,
            output_contract=output_contract,
            risk_level=risk_level,
            approval_policy=approval_policy,
            required_authorization_level=resolved_authorization_level,
            audit_payload_fields=audit_payload_fields,
            mutates_state=mutates_state,
        )
        self._validate_definition(definition)
        self._tools[name] = definition
        return definition

    def register_definition(self, definition: ToolDefinition) -> None:
        if definition.name in self._tools:
            raise ValueError(f"Tool already registered: {definition.name}")
        self._validate_definition(definition)
        self._tools[definition.name] = definition

    def get(self, name: str) -> ToolDefinition:
        if name not in self._tools:
            raise KeyError(f"Tool not found: {name}")
        return self._tools[name]

    def list_tools(self) -> list[str]:
        return list(self._tools.keys())

    def list_definitions(self) -> list[ToolDefinition]:
        return list(self._tools.values())

    def _validate_definition(self, definition: ToolDefinition) -> None:
        if definition.input_contract is None:
            raise ValueError(f"Tool `{definition.name}` must declare an input contract.")
        if definition.output_contract is None:
            raise ValueError(f"Tool `{definition.name}` must declare an output contract.")
        if definition.risk_level is None:
            raise ValueError(f"Tool `{definition.name}` must declare a risk level.")
        if definition.approval_policy is None:
            raise ValueError(f"Tool `{definition.name}` must declare an approval policy.")
        if not definition.audit_payload_fields:
            raise ValueError(f"Tool `{definition.name}` must declare minimum audit payload fields.")

        if definition.mutates_state:
            if definition.required_authorization_level < AuthorizationLevel.LEVEL_2:
                raise ValueError(
                    f"Stateful tool `{definition.name}` must require authorization level 2 or 3."
                )
            if definition.approval_policy == ApprovalPolicy.AUTO_APPROVE:
                raise ValueError(
                    f"Stateful tool `{definition.name}` cannot use an auto-approve policy."
                )
