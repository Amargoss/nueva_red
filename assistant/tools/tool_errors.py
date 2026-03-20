from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from assistant.tools.contracts import SchemaValidationIssue


@dataclass(slots=True)
class ToolError(Exception):
    code: str
    message: str
    tool_name: str
    details: dict[str, Any] = field(default_factory=dict)

    def __str__(self) -> str:
        return self.message


class ToolNotRegisteredError(ToolError):
    def __init__(self, tool_name: str) -> None:
        super().__init__(
            code="tool_not_registered",
            message=f"Tool `{tool_name}` is not registered.",
            tool_name=tool_name,
        )


class ToolInputValidationError(ToolError):
    def __init__(self, tool_name: str, issues: list[SchemaValidationIssue]) -> None:
        super().__init__(
            code="tool_input_invalid",
            message=f"Tool `{tool_name}` received invalid input.",
            tool_name=tool_name,
            details={
                "issues": [
                    {
                        "field": issue.field_name,
                        "message": issue.message,
                        "expected": issue.expected,
                        "actual": issue.actual,
                    }
                    for issue in issues
                ]
            },
        )


class ToolOutputValidationError(ToolError):
    def __init__(self, tool_name: str, issues: list[SchemaValidationIssue]) -> None:
        super().__init__(
            code="tool_output_invalid",
            message=f"Tool `{tool_name}` returned an invalid output payload.",
            tool_name=tool_name,
            details={
                "issues": [
                    {
                        "field": issue.field_name,
                        "message": issue.message,
                        "expected": issue.expected,
                        "actual": issue.actual,
                    }
                    for issue in issues
                ]
            },
        )


class ToolAuthorizationError(ToolError):
    def __init__(self, tool_name: str, reason: str, *, status: str, details: dict[str, Any] | None = None) -> None:
        payload = {"status": status}
        if details:
            payload.update(details)
        super().__init__(
            code="tool_authorization_denied",
            message=reason,
            tool_name=tool_name,
            details=payload,
        )


class LinuxToolError(ToolError):
    def __init__(
        self,
        *,
        code: str,
        tool_name: str,
        message: str,
        cause: str,
        suggestion: str,
        risk: str,
        next_step: str,
        details: dict[str, Any] | None = None,
    ) -> None:
        payload = {
            "cause": cause,
            "suggestion": suggestion,
            "risk": risk,
            "next_step": next_step,
        }
        if details:
            payload.update(details)
        super().__init__(code=code, message=message, tool_name=tool_name, details=payload)


class ToolExecutionFailedError(ToolError):
    def __init__(self, tool_name: str, original_error: Exception) -> None:
        super().__init__(
            code="tool_execution_failed",
            message=f"Tool `{tool_name}` execution failed: {original_error}",
            tool_name=tool_name,
            details={
                "exception_type": type(original_error).__name__,
            },
        )
