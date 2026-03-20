from __future__ import annotations

from pathlib import Path

from assistant.tools.linux_policy import LinuxPolicy
from assistant.tools.tool_errors import LinuxToolError


class FilesystemTool:
    def __init__(self, policy: LinuxPolicy) -> None:
        self.policy = policy

    def read_text(self, payload: dict) -> dict:
        purpose = str(payload.get("purpose", "filesystem"))
        path = self.policy.resolve_allowed_path(payload["path"], tool_name="filesystem_tool", purpose=purpose)
        max_bytes = int(payload.get("max_bytes", 4096))
        if not path.exists():
            raise LinuxToolError(
                code="linux_file_missing",
                tool_name="filesystem_tool",
                message=f"File `{path}` does not exist.",
                cause="The requested file is missing.",
                suggestion="Verify the filename and that it exists inside the allowed root.",
                risk="low",
                next_step="Retry with a valid existing file path.",
                details={"path": str(path)},
            )
        if path.is_dir():
            raise LinuxToolError(
                code="linux_path_is_directory",
                tool_name="filesystem_tool",
                message=f"`{path}` is a directory, not a file.",
                cause="The tool only supports reading files.",
                suggestion="Point to a specific file inside the directory.",
                risk="low",
                next_step="Retry with a file path.",
                details={"path": str(path)},
            )
        content = path.read_text(encoding="utf-8")[:max_bytes]
        return {
            "path": str(path),
            "content": content,
            "bytes_read": len(content.encode("utf-8")),
        }

    def list_directory(self, payload: dict) -> dict:
        purpose = str(payload.get("purpose", "filesystem"))
        path = self.policy.resolve_allowed_path(payload["path"], tool_name="filesystem_tool", purpose=purpose)
        if not path.exists() or not path.is_dir():
            raise LinuxToolError(
                code="linux_directory_missing",
                tool_name="filesystem_tool",
                message=f"Directory `{path}` is not available.",
                cause="The requested safe root directory does not exist.",
                suggestion="Check the path and ensure it is a directory under an allowed root.",
                risk="low",
                next_step="Retry with an existing directory path.",
                details={"path": str(path)},
            )
        return {
            "path": str(path),
            "entries": sorted(item.name for item in path.iterdir()),
        }
