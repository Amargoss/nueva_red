from pathlib import Path

from assistant.audio.audio_io import AudioIO


def test_audio_io_writes_wav_file() -> None:
    path = AudioIO.write_wav_bytes(b"\x00\x00\x01\x01")
    assert Path(path).exists()


def test_audio_io_play_returns_wav_path() -> None:
    path = AudioIO.play_wav_bytes(b"\x00\x00\x01\x01")
    assert Path(path).exists()
