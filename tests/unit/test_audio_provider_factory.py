import os

from assistant.audio.providers import create_stt_provider, create_tts_provider
from assistant.audio.stt.mock_provider import MockSTT
from assistant.audio.stt.faster_whisper_file_adapter import FasterWhisperFileAdapter
from assistant.audio.tts.mock_provider import MockTTS
from assistant.audio.tts.xtts_file_adapter import XTTSFileAdapter


def test_default_providers_are_mock():
    os.environ.pop("AVI_STT_PROVIDER", None)
    os.environ.pop("AVI_TTS_PROVIDER", None)

    stt = create_stt_provider()
    tts = create_tts_provider()

    assert isinstance(stt, MockSTT)
    assert isinstance(tts, MockTTS)


def test_select_mock_explicit():
    os.environ["AVI_STT_PROVIDER"] = "mock"
    os.environ["AVI_TTS_PROVIDER"] = "mock"

    stt = create_stt_provider()
    tts = create_tts_provider()

    assert isinstance(stt, MockSTT)
    assert isinstance(tts, MockTTS)


def test_select_real_adapters():
    os.environ["AVI_STT_PROVIDER"] = "faster_whisper"
    os.environ["AVI_TTS_PROVIDER"] = "xtts"

    stt = create_stt_provider()
    tts = create_tts_provider()

    assert isinstance(stt, FasterWhisperFileAdapter)
    assert isinstance(tts, XTTSFileAdapter)
