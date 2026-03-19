from assistant.audio.stt.faster_whisper_provider import FasterWhisperSTT


def test_faster_whisper_returns_empty_for_empty_audio() -> None:
    provider = FasterWhisperSTT()
    assert provider.transcribe(b"") == ""


def test_faster_whisper_provider_init() -> None:
    provider = FasterWhisperSTT()
    assert provider is not None
    assert provider.model_name == "small"
