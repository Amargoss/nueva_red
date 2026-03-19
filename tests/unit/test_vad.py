from assistant.audio.vad import SimpleVAD


def test_vad_detects_empty_as_silence() -> None:
    vad = SimpleVAD()
    assert vad.is_speech(b"") is False


def test_vad_detects_zero_bytes_as_silence() -> None:
    vad = SimpleVAD()
    assert vad.is_speech(b"\x00\x00\x00") is False


def test_vad_detects_non_zero_bytes_as_speech() -> None:
    vad = SimpleVAD()
    assert vad.is_speech(b"\x00\x01\x00") is True
