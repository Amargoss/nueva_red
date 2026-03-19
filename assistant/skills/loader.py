from __future__ import annotations

from importlib import import_module
import json
from pathlib import Path
from typing import Any

from assistant.config.models import SkillDescriptor, SkillMetrics
from assistant.security.signing import SkillSignatureVerifier


class SkillLoader:
    def __init__(self, skills_root: Path | None = None) -> None:
        self.skills_root = skills_root or Path(__file__).resolve().parent
        self.verifier = SkillSignatureVerifier()

    def _validate_version(self, version: str) -> None:
        parts = version.split('.')
        if len(parts) != 3 or not all(p.isdigit() for p in parts):
            raise ValueError(f"Invalid semantic version '{version}'")

    def discover(self) -> list[tuple[SkillDescriptor, Any]]:
        discovered: list[tuple[SkillDescriptor, Any]] = []
        for manifest in self.skills_root.glob("*/manifest.json"):
            data = json.loads(manifest.read_text())
            self._validate_version(data.get("version", "0.1.0"))

            module_path, class_name = data["entrypoint"].rsplit(":", 1)
            module = import_module(module_path)
            skill_class = getattr(module, class_name)
            skill_file = Path(module.__file__ or "")
            if not self.verifier.verify(skill_file, data.get("signature")):
                raise ValueError(f"Signature verification failed for skill '{data['name']}'")

            descriptor = SkillDescriptor(
                name=data["name"],
                description=data.get("description", ""),
                entrypoint=data["entrypoint"],
                version=data.get("version", "0.1.0"),
                tags=data.get("tags", []),
                permissions=data.get("permissions", []),
                metrics=SkillMetrics(**data.get("metrics", {})),
            )
            discovered.append((descriptor, skill_class()))
        return discovered
