import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


@pytest.fixture(autouse=True)
def isolated_memory_db(monkeypatch, tmp_path):
    """Force tests to use an isolated writable SQLite database path."""
    db_path = tmp_path / "assistant_test_memory.db"
    monkeypatch.setenv("MEMORY_DATABASE_URL", f"sqlite:///{db_path}")
