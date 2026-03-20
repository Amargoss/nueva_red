from __future__ import annotations

import os
import signal
import subprocess

from assistant.tools.tool_errors import LinuxToolError


class ProcessTool:
    def __init__(self, approved_services: tuple[str, ...] = ()) -> None:
        self.approved_services = approved_services

    def list_processes(self, payload: dict) -> dict:
        limit = int(payload.get("limit", 10))
        result = subprocess.run(
            ["ps", "-eo", "pid=,comm=,%cpu=,%mem="],
            check=True,
            capture_output=True,
            text=True,
        )
        processes = []
        for line in result.stdout.splitlines()[:limit]:
            parts = line.split()
            if len(parts) < 4:
                continue
            processes.append(
                {
                    "pid": int(parts[0]),
                    "command": parts[1],
                    "cpu": float(parts[2]),
                    "memory": float(parts[3]),
                }
            )
        return {"processes": processes}

    def inspect_service(self, payload: dict) -> dict:
        service_name = str(payload["service_name"])
        if self.approved_services and service_name not in self.approved_services:
            raise LinuxToolError(
                code="linux_service_not_approved",
                tool_name="process_tool",
                message=f"Service `{service_name}` is not on the approved allowlist.",
                cause="Only explicitly approved services may be inspected.",
                suggestion="Retry with an approved service name.",
                risk="medium",
                next_step="Ask an admin owner to allowlist the service if needed.",
                details={"service_name": service_name},
            )
        try:
            result = subprocess.run(
                ["systemctl", "show", service_name, "--property=Id,LoadState,ActiveState,SubState,UnitFileState"],
                check=True,
                capture_output=True,
                text=True,
            )
        except (FileNotFoundError, subprocess.CalledProcessError) as exc:
            raise LinuxToolError(
                code="linux_service_inspection_failed",
                tool_name="process_tool",
                message=f"Could not inspect service `{service_name}`.",
                cause=str(exc),
                suggestion="Verify that systemd is available and the service name is correct.",
                risk="low",
                next_step="Retry on a Linux host with systemd and an approved service name.",
                details={"service_name": service_name},
            ) from exc
        details = {}
        for line in result.stdout.splitlines():
            if "=" not in line:
                continue
            key, value = line.split("=", 1)
            details[key.lower()] = value
        return {"service_name": service_name, "details": details}

    def signal_process(self, payload: dict) -> dict:
        pid = int(payload["pid"])
        sig = int(payload.get("signal", signal.SIGTERM))
        dry_run = bool(payload.get("dry_run", True))
        if pid <= 1:
            raise LinuxToolError(
                code="linux_process_protected",
                tool_name="process_tool",
                message="Protected or invalid PID requested.",
                cause="PID 1 and non-positive PIDs are not eligible for local control.",
                suggestion="Select a non-critical process with a valid PID.",
                risk="high",
                next_step="Retry with a safe PID greater than 1.",
                details={"pid": pid},
            )
        if dry_run:
            return {"pid": pid, "signal": sig, "status": "approval-required-dry-run"}
        os.kill(pid, sig)
        return {"pid": pid, "signal": sig, "status": "signal-sent"}
