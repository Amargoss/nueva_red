from __future__ import annotations

from pathlib import Path

from assistant.skills.base_skill import BaseSkill


class PdfReaderSkill(BaseSkill):
    def run(self, path: str = "", max_chars: int = 2000, **kwargs):
        p = Path(path)
        if not path or not p.exists():
            return {"error": "file_not_found", "path": path}

        try:
            from pypdf import PdfReader
        except Exception:
            return {"error": "pypdf_not_installed", "path": path}

        reader = PdfReader(str(p))
        pages_text = []
        for page in reader.pages:
            try:
                pages_text.append(page.extract_text() or "")
            except Exception:
                pages_text.append("")

        full_text = "\n".join(pages_text).strip()
        return {
            "path": path,
            "pages": len(reader.pages),
            "text_preview": full_text[:max_chars],
            "characters": len(full_text),
            "metadata": {k: str(v) for k, v in (reader.metadata or {}).items()},
        }
