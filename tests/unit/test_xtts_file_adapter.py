import pytest

from assistant.audio.tts.xtts_file_adapter import XTTSFileAdapter


def test_xtts_file_adapter_init() -> None:
    adapter = XTTSFileAdapter()
    assert adapter is not None


def test_xtts_file_adapter_empty_text_returns_empty_bytes() -> None:
    adapter = XTTSFileAdapter()
    assert adapter.synthesize("") == b""


def test_xtts_file_adapter_raises_runtime_error_when_backend_missing() -> None:
    adapter = XTTSFileAdapter()

    try:
        adapter.synthesize("hola")
    except RuntimeError:
        assert True
    except Exception as exc:
        pytest.fail(f"Se esperaba RuntimeError o backend funcional, pero llegó: {exc}")
