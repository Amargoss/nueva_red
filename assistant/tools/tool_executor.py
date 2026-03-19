from __future__ import annotations

from typing import Any

from assistant.orchestration.execution_context import ExecutionContext
from assistant.tools.tool_registry import ToolRegistry


class ToolExecutor:
    """
    Executes tools requested by agents.
    """

    def __init__(self, registry: ToolRegistry) -> None:
        self.registry = registry

    def execute(self, context: ExecutionContext) -> None:

        if context.policy is None:
            raise RuntimeError("Execution policy missing")

        if not context.policy.allowed_tools:
            return

        for tool_name in context.policy.allowed_tools:

            tool = self.registry.get(tool_name)

            result = tool(context.request.normalized_text)

            context.output_envelope = context.output_envelope or {}

            context.output_envelope[tool_name] = result

        context.add_audit("tools.executed")
