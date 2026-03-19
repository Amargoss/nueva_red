import pytest

import assistant.interface.auth as auth_module


def test_missing_jwt_dependency_message(monkeypatch):
    monkeypatch.setattr(auth_module, "jwt", None)
    monkeypatch.setenv("ALLOW_INSECURE_DEV_AUTH", "false")
    a = auth_module.OIDCAuthenticator()
    with pytest.raises(PermissionError) as exc:
        a.validate("Bearer token")
    assert "PyJWT dependency missing" in str(exc.value)
