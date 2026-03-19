from run_avi_voice import normalize_text, should_exit, should_process


def test_normalize_text() -> None:
    assert normalize_text("  AVI Hola  ") == "avi hola"


def test_should_exit_accepts_exit_words() -> None:
    assert should_exit("salir") is True
    assert should_exit("exit") is True
    assert should_exit("quit") is True
    assert should_exit("terminar") is True
    assert should_exit("adios") is True
    assert should_exit("adiós") is True
    assert should_exit("chau") is True


def test_should_exit_rejects_normal_text() -> None:
    assert should_exit("hola avi") is False
    assert should_exit("enciende la luz") is False


def test_should_process_requires_wake_word_or_exit() -> None:
    assert should_process("hola avi") is True
    assert should_process("AVI enciende la luz") is True
    assert should_process("terminar") is True
    assert should_process("salir") is True
    assert should_process("hola mundo") is False
    assert should_process("") is False
