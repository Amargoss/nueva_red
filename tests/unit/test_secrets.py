from assistant.security.secrets import SecretsManager


def test_env_secret_rotation(monkeypatch):
    monkeypatch.setenv("SECRETS_PROVIDER", "env")
    sm = SecretsManager()
    sm.rotate("API_KEY", "abc123")
    assert sm.get("API_KEY") == "abc123"
    assert sm.last_rotated("API_KEY") is not None
