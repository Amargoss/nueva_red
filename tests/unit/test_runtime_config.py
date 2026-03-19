from assistant.runtime.runtime_config import RuntimeConfig


def test_runtime_config_defaults() -> None:
    assert RuntimeConfig.listen_timeout_seconds() > 0
    assert RuntimeConfig.phrase_time_limit_seconds() > 0
    assert RuntimeConfig.microphone_sample_rate() is None
    assert RuntimeConfig.ambient_noise_adjust_seconds() > 0
    assert RuntimeConfig.min_transcript_length() >= 1


def test_runtime_config_microphone_device_index_default() -> None:
    assert RuntimeConfig.microphone_device_index() is None
