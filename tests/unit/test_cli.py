from assistant.interface.cli import AssistantCLI


def test_cli_exit(monkeypatch, capsys):
    cli = AssistantCLI(lambda q: {"outputs": [{"output": "ok"}], "reflection": "r"})
    monkeypatch.setattr("builtins.input", lambda _: "exit")
    cli.start()
    out = capsys.readouterr().out
    assert "Goodbye" in out
