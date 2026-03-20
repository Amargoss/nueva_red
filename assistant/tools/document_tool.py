from __future__ import annotations

from assistant.tools.filesystem_tool import FilesystemTool
from assistant.tools.linux_policy import LinuxPolicy


class DocumentTool:
    def __init__(self, policy: LinuxPolicy) -> None:
        self.policy = policy
        self.filesystem_tool = FilesystemTool(policy)

    def read_document(self, payload: dict) -> dict:
        path = self.policy.resolve_allowed_path(payload["path"], tool_name="document_tool", purpose="filesystem")
        self.policy.ensure_text_file(path, tool_name="document_tool")
        file_payload = self.filesystem_tool.read_text({"path": str(path), "max_bytes": payload.get("max_bytes", 8192), "purpose": "filesystem"})
        lines = file_payload["content"].splitlines()
        return {
            "path": file_payload["path"],
            "content": file_payload["content"],
            "line_count": len(lines),
            "document_type": path.suffix.lower().lstrip("."),
        }

    def read_log(self, payload: dict) -> dict:
        path = self.policy.resolve_allowed_path(payload["path"], tool_name="document_tool", purpose="logs")
        self.policy.ensure_text_file(path, tool_name="document_tool")
        file_payload = self.filesystem_tool.read_text({"path": str(path), "max_bytes": payload.get("max_bytes", 8192), "purpose": "logs"})
        lines = file_payload["content"].splitlines()
        return {
            "path": file_payload["path"],
            "content": file_payload["content"],
            "line_count": len(lines),
            "document_type": "log",
        }
