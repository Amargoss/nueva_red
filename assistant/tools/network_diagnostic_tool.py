from __future__ import annotations

import socket

from assistant.tools.tool_errors import LinuxToolError


class NetworkDiagnosticTool:
    def inspect_host(self, payload: dict) -> dict:
        host = str(payload.get("host", "localhost"))
        try:
            infos = socket.getaddrinfo(host, None)
        except socket.gaierror as exc:
            raise LinuxToolError(
                code="linux_network_resolution_failed",
                tool_name="network_diagnostic_tool",
                message=f"Could not resolve host `{host}`.",
                cause=str(exc),
                suggestion="Verify the hostname or use `localhost`/a resolvable DNS entry.",
                risk="low",
                next_step="Retry with a valid host name.",
                details={"host": host},
            ) from exc
        addresses = sorted({info[4][0] for info in infos})
        return {"host": host, "addresses": addresses}
