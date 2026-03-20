from __future__ import annotations

from typing import Any

from assistant.authorization.operation_guard import OperationGuard
from assistant.orchestration.execution_context import (
    ExecutionContext,
    ToolExecutionResult,
)
from assistant.tools.tool_errors import (
    LinuxToolError,
    ToolAuthorizationError,
    ToolError,
    ToolExecutionFailedError,
    ToolInputValidationError,
    ToolNotRegisteredError,
    ToolOutputValidationError,
)
from assistant.tools.tool_registry import ToolRegistry


class ToolExecutor:
    """
    Executes registered tools through the controlled tool plane.
    """

    def __init__(
        self,
        registry: ToolRegistry,
        *,
        operation_guard: OperationGuard | None = None,
        audit_logger: Any | None = None,
    ) -> None:
        self.registry = registry
        self.operation_guard = operation_guard or OperationGuard()
        self.audit_logger = audit_logger

    def execute(self, context: ExecutionContext) -> None:
        if not context.tool_execution_allowed or not context.tool_requests:
            return

        results: list[ToolExecutionResult] = []
        for request in context.tool_requests:
            try:
                definition = self.registry.get(request.tool_name)
                decision = self.operation_guard.evaluate(
                    user_role=context.request.user_role,
                    required_level=definition.required_authorization_level,
                    approval_granted=context.request.approval_granted,
                    approval_policy=definition.approval_policy,
                    operation_name=definition.name,
                    risk_level=definition.risk_level.value,
                    mutates_state=definition.mutates_state,
                )
                if not decision.allowed:
                    raise ToolAuthorizationError(
                        definition.name,
                        decision.reason,
                        status=decision.status.value,
                        details=decision.metadata,
                    )

                input_issues = definition.input_contract.validate(request.input_payload)
                if input_issues:
                    raise ToolInputValidationError(definition.name, input_issues)

                raw_result = self._invoke(definition.handler, request.input_payload)
                normalized_result = self._normalize_output(raw_result)

                output_issues = definition.output_contract.validate(normalized_result)
                if output_issues:
                    raise ToolOutputValidationError(definition.name, output_issues)

                audit_payload = self._audit_payload(request.input_payload, normalized_result, definition.audit_payload_fields)
                audit_id = self._log_tool_execution(
                    context=context,
                    request=request,
                    definition=definition,
                    status="success",
                    details={
                        "risk_level": definition.risk_level.value,
                        "approval_policy": definition.approval_policy.value,
                        "mutates_state": definition.mutates_state,
                        **audit_payload,
                    },
                )
                results.append(
                    ToolExecutionResult(
                        success=True,
                        tool_name=definition.name,
                        result=normalized_result,
                        error_code=None,
                        error_message=None,
                        metadata={
                            "risk_level": definition.risk_level.value,
                            "approval_policy": definition.approval_policy.value,
                            "audit_id": audit_id,
                        },
                    )
                )
            except ToolNotRegisteredError as exc:
                results.append(self._error_result(exc, request.tool_name, context))
            except KeyError:
                exc = ToolNotRegisteredError(request.tool_name)
                results.append(self._error_result(exc, request.tool_name, context))
            except (ToolAuthorizationError, ToolInputValidationError, ToolOutputValidationError, LinuxToolError, ToolError) as exc:
                results.append(self._error_result(exc, request.tool_name, context))
            except Exception as exc:  # pragma: no cover - defensive fallback
                wrapped = ToolExecutionFailedError(request.tool_name, exc)
                results.append(self._error_result(wrapped, request.tool_name, context))

        context.tool_results.extend(results)
        context.output_envelope = context.output_envelope or {}
        context.output_envelope["tool_results"] = [
            {
                "tool_name": result.tool_name,
                "success": result.success,
                "result": result.result,
                "error_code": result.error_code,
                "error_message": result.error_message,
                "metadata": result.metadata,
            }
            for result in results
        ]
        for result in results:
            context.output_envelope[result.tool_name] = result.result
        context.add_audit(
            "tools.executed",
            tool_count=len(results),
            success_count=sum(1 for result in results if result.success),
            failure_count=sum(1 for result in results if not result.success),
        )

    def _invoke(self, handler: Any, payload: dict[str, Any]) -> Any:
        return handler(payload)

    def _normalize_output(self, result: Any) -> Any:
        if hasattr(result, "to_dict"):
            return result.to_dict()
        return result

    def _audit_payload(
        self,
        input_payload: dict[str, Any],
        result_payload: Any,
        audit_fields: tuple[str, ...],
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {}
        for field_name in audit_fields:
            if field_name in input_payload:
                payload[field_name] = input_payload[field_name]
            elif isinstance(result_payload, dict) and field_name in result_payload:
                payload[field_name] = result_payload[field_name]
        return payload

    def _log_tool_execution(self, *, context: ExecutionContext, request: Any, definition: Any, status: str, details: dict[str, Any]) -> str | None:
        if self.audit_logger is None:
            return None
        logger = self.audit_logger
        if hasattr(logger, "log_tool_execution"):
            return logger.log_tool_execution(
                request_id=context.request.request_id,
                actor=request.invoked_by,
                tool_name=definition.name,
                status=status,
                details=details,
                tenant_id=context.request.user_id,
            )
        return None

    def _error_result(self, error: Exception, tool_name: str, context: ExecutionContext) -> ToolExecutionResult:
        details = getattr(error, "details", {})
        audit_id = None
        if self.audit_logger is not None and hasattr(self.audit_logger, "log_tool_execution"):
            audit_id = self.audit_logger.log_tool_execution(
                request_id=context.request.request_id,
                actor="supervisor.tool_executor",
                tool_name=tool_name,
                status="failed",
                details={"error": str(error), **details},
                tenant_id=context.request.user_id,
            )
        return ToolExecutionResult(
            success=False,
            tool_name=tool_name,
            result=None,
            error_code=getattr(error, "code", "tool_execution_failed"),
            error_message=str(error),
            metadata={
                **details,
                "audit_id": audit_id,
            },
        )
