import os

import pytest

from assistant.interface.auth import OIDCAuthenticator


def test_oidc_rejects_missing_token():
    auth = OIDCAuthenticator()
    with pytest.raises(PermissionError):
        auth.validate(None)


def test_dev_token_validation_when_enabled(monkeypatch):
    monkeypatch.setenv("ALLOW_INSECURE_DEV_AUTH", "true")
    auth = OIDCAuthenticator()
    claims = auth.validate("Bearer alice|tenant-a|admin,user")
    assert claims.sub == "alice"
    assert claims.tenant == "tenant-a"
    assert "admin" in claims.roles
