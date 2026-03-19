import pytest

from assistant.audio.tts.xtts_provider import XTTSProvider


def test_xtts_returns_empty_for_empty_text() -> None:
    provider = XTTSProvider()
    assert provider.synthesize("") == b""


def test_xtts_raises_runtime_error_when_dependency_missing() -> None:
    provider = XTTSProvider()

    with pytest.raises(RuntimeError):
        provider.synthesize("hola")
