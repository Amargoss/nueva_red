from __future__ import annotations

from pathlib import Path

import pytest

from assistant.skills.email.skill import EmailSkill
from assistant.skills.pdf_reader.skill import PdfReaderSkill
from assistant.skills.web_search.skill import WebSearchSkill


def test_web_search_skill_parses_realistic_html(monkeypatch):
    html = '''
    <a class="result__a" href="https://example.com/a">Result <b>A</b></a>
    <a class="result__a" href="https://example.com/b">Result B</a>
    '''
    skill = WebSearchSkill()
    monkeypatch.setattr(skill, "_fetch_html", lambda query: html)

    out = skill.run(query="avi08", max_results=2)
    assert out["query"] == "avi08"
    assert len(out["results"]) == 2
    assert out["results"][0]["title"] == "Result A"


def test_email_skill_dry_run_mode(monkeypatch):
    monkeypatch.setenv("EMAIL_DRY_RUN", "true")
    out = EmailSkill().run(to="team@example.com", subject="s", body="hello")
    assert out["status"] == "dry_run"
    assert out["to"] == "team@example.com"


def test_pdf_reader_skill_with_generated_pdf(tmp_path):
    pypdf = pytest.importorskip("pypdf")

    pdf_path = tmp_path / "sample.pdf"
    writer = pypdf.PdfWriter()
    writer.add_blank_page(width=72, height=72)
    with pdf_path.open("wb") as f:
        writer.write(f)

    out = PdfReaderSkill().run(path=str(pdf_path))
    assert out["path"] == str(pdf_path)
    assert out["pages"] == 1
    assert "metadata" in out


def test_pdf_reader_missing_file():
    out = PdfReaderSkill().run(path=str(Path("/tmp/does-not-exist.pdf")))
    assert out["error"] == "file_not_found"
