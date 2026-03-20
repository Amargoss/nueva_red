from __future__ import annotations

from assistant.audio.gateway import AudioGateway
from assistant.audio.stt.faster_whisper_file_adapter import FasterWhisperFileAdapter
from assistant.audio.stt.mock_provider import MockSTT
from assistant.audio.tts.mock_provider import MockTTS
from assistant.audio.tts.xtts_file_adapter import XTTSFileAdapter
from assistant.config.audio_config import AudioConfig


def create_stt_provider():
    provider = AudioConfig.stt_provider()

    if provider == "mock":
        return MockSTT()

    if provider == "faster_whisper":
        return FasterWhisperFileAdapter()

    raise ValueError(f"Unknown STT provider: {provider}")


def create_tts_provider():
    provider = AudioConfig.tts_provider()

    if provider == "mock":
        return MockTTS()

    if provider == "xtts":
        return XTTSFileAdapter()

    raise ValueError(f"Unknown TTS provider: {provider}")


def create_audio_gateway(*, pipeline=None, session_manager=None, vad=None) -> AudioGateway:
    return AudioGateway(
        create_stt_provider(),
        create_tts_provider(),
        pipeline=pipeline,
        session_manager=session_manager,
        vad=vad,
    )
