from __future__ import annotations

import getpass
import os
import platform
import socket


class LinuxSystemTool:
    def inspect_system(self, payload: dict) -> dict:
        return {
            "hostname": socket.gethostname(),
            "platform": platform.platform(),
            "kernel": platform.release(),
            "user": getpass.getuser(),
            "cwd": os.getcwd(),
            "loadavg": list(os.getloadavg()) if hasattr(os, "getloadavg") else [],
        }
