from __future__ import annotations

from hashlib import sha256
from pathlib import Path


class SkillSignatureVerifier:
    def compute_hash(self, file_path: Path) -> str:
        return sha256(file_path.read_bytes()).hexdigest()

    def verify(self, file_path: Path, expected_signature: str | None) -> bool:
        if not expected_signature:
            return False
        return self.compute_hash(file_path) == expected_signature
