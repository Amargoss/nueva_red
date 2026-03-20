from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from assistant.tools.tool_errors import LinuxToolError


@dataclass(slots=True)
class LinuxPolicy:
    allowed_roots: tuple[Path, ...]
    allowed_log_roots: tuple[Path, ...] = field(default_factory=tuple)
    blocked_roots: tuple[Path, ...] = field(
        default_factory=lambda: tuple(Path(path) for path in ("/etc", "/proc", "/sys", "/dev", "/root"))
    )

    def resolve_allowed_path(self, raw_path: str, *, tool_name: str, purpose: str) -> Path:
        candidate = Path(raw_path).expanduser().resolve()

        if any(self._is_relative_to(candidate, blocked_root) for blocked_root in self.blocked_roots):
            raise LinuxToolError(
                code="linux_path_blocked",
                tool_name=tool_name,
                message=f"Access to `{candidate}` is blocked by Linux policy.",
                cause="The requested path is classified as sensitive.",
                suggestion="Use a configured safe root or copy the file into an allowlisted workspace.",
                risk="high",
                next_step="Choose a path inside an allowed root and retry.",
                details={"path": str(candidate), "purpose": purpose},
            )

        roots = self.allowed_roots if purpose != "logs" else self.allowed_log_roots or self.allowed_roots
        if not any(self._is_relative_to(candidate, root.resolve()) for root in roots):
            raise LinuxToolError(
                code="linux_path_not_allowed",
                tool_name=tool_name,
                message=f"Path `{candidate}` is outside the configured safe roots.",
                cause="The path is not under an allowlisted Linux root.",
                suggestion="Move or expose the target file under an allowed workspace root.",
                risk="medium",
                next_step="Retry with a path inside an allowed root.",
                details={"path": str(candidate), "purpose": purpose},
            )
        return candidate

    def ensure_text_file(self, path: Path, *, tool_name: str) -> None:
        allowed_suffixes = {".txt", ".md", ".log", ".json", ".yaml", ".yml", ".cfg", ".ini"}
        if path.suffix.lower() not in allowed_suffixes:
            raise LinuxToolError(
                code="linux_document_not_supported",
                tool_name=tool_name,
                message=f"Unsupported document type for `{path.name}`.",
                cause="The requested document extension is not in the safe text allowlist.",
                suggestion="Use plain text, markdown, log, json, yaml or ini files.",
                risk="low",
                next_step="Convert the document to an allowlisted text format.",
                details={"path": str(path)},
            )

    def _is_relative_to(self, path: Path, root: Path) -> bool:
        try:
            path.relative_to(root)
            return True
        except ValueError:
            return False
