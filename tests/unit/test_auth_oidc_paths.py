import json
from types import SimpleNamespace

import pytest

from assistant.interface.auth import OIDCAuthenticator


def test_invalid_dev_format(monkeypatch):
    monkeypatch.setenv("ALLOW_INSECURE_DEV_AUTH", "true")
    auth = OIDCAuthenticator()
    with pytest.raises(PermissionError):
        auth.validate("Bearer badtoken")


def test_jwks_missing_configuration(monkeypatch):
    monkeypatch.delenv("ALLOW_INSECURE_DEV_AUTH", raising=False)
    monkeypatch.delenv("OIDC_ISSUER", raising=False)
    monkeypatch.delenv("OIDC_JWKS_URL", raising=False)
    auth = OIDCAuthenticator()
    with pytest.raises(PermissionError):
        auth.validate("Bearer abc.def.ghi")


def test_jwks_validation_path(monkeypatch):
    import assistant.interface.auth as auth_module

    if auth_module.jwt is None:
        pytest.skip("PyJWT not installed in environment")

    monkeypatch.setenv("OIDC_ISSUER", "https://issuer")
    monkeypatch.setenv("OIDC_AUDIENCE", "avi08-assistant")
    auth = OIDCAuthenticator()

    class FakeResp:
        def read(self):
            payload = {"keys": [{"kid": "k1", "kty": "RSA"}]}
            return json.dumps(payload).encode()

    monkeypatch.setattr(auth_module, "urlopen", lambda *a, **k: FakeResp())
    monkeypatch.setattr(
        auth_module.jwt,
        "get_unverified_header",
        lambda _: {"kid": "k1", "alg": "RS256"},
    )
    monkeypatch.setattr(
        auth_module.jwt,
        "algorithms",
        SimpleNamespace(
            RSAAlgorithm=SimpleNamespace(from_jwk=lambda _: "public-key")
        ),
    )
    monkeypatch.setattr(
        auth_module.jwt,
        "decode",
        lambda *a, **k: {"sub": "u1", "tenant": "default", "roles": ["admin"]},
    )

    claims = auth.validate("Bearer token")
    assert claims.sub == "u1"
    assert claims.tenant == "default"
    assert claims.roles == ["admin"]
