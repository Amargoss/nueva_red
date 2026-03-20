from assistant.audio.vad import SimpleVAD


def test_vad_detects_empty_as_silence() -> None:
    vad = SimpleVAD()
    analysis = vad.analyze(b"")
    assert analysis.is_empty is True
    assert analysis.is_speech is False


def test_vad_detects_zero_bytes_as_silence() -> None:
    vad = SimpleVAD()
    analysis = vad.analyze(b"\x00\x00\x00")
    assert analysis.is_silence is True
    assert analysis.is_speech is False


def test_vad_detects_non_zero_bytes_as_speech() -> None:
    vad = SimpleVAD()
    analysis = vad.analyze(b"\x00\x01\x00")
    assert analysis.is_speech is True
    assert analysis.is_empty is False
