from assistant.audio.stt.faster_whisper_file_adapter import FasterWhisperFileAdapter


def test_faster_whisper_file_adapter_init() -> None:
    adapter = FasterWhisperFileAdapter(model_size="base")
    assert adapter is not None
    assert adapter._model is None


def test_faster_whisper_file_adapter_empty_audio_returns_empty() -> None:
    adapter = FasterWhisperFileAdapter(model_size="base")
    assert adapter.transcribe(b"") == ""
