from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class SandboxPolicy:
    blocked_modules: set[str] = field(default_factory=lambda: {"os.system", "subprocess.Popen"})
    api_whitelist: set[str] = field(
        default_factory=lambda: {
            "https://api.openai.com",
            "https://openrouter.ai",
            "https://api.mistral.ai",
            "https://api.deepgram.com",
            "https://vision.googleapis.com",
        }
    )
    timeout_seconds: int = 10
    max_memory_mb: int = 512

    def is_api_allowed(self, url: str) -> bool:
        return any(url.startswith(prefix) for prefix in self.api_whitelist)
