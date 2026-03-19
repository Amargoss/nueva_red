import base64
import types

from assistant.security.secrets import AWSKMSBackend, VaultBackend


class FakeResp:
    def __init__(self, status_code=200, payload=None):
        self.status_code = status_code
        self._payload = payload or {}

    def json(self):
        return self._payload

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError("bad")


def test_vault_backend_read_write(monkeypatch):
    called = {}

    def fake_get(url, headers, timeout):
        called["get"] = url
        return FakeResp(payload={"data": {"data": {"value": "secret"}}})

    def fake_post(url, headers, json, timeout):
        called["post"] = json
        return FakeResp()

    req = types.SimpleNamespace(get=fake_get, post=fake_post)
    monkeypatch.setitem(__import__("sys").modules, "requests", req)

    vb = VaultBackend("http://vault", "tok")
    assert vb.read("key1") == "secret"
    vb.write("key1", "v")
    assert called["post"]["data"]["value"] == "v"


def test_aws_kms_backend(monkeypatch):
    class KMS:
        def decrypt(self, CiphertextBlob):
            return {"Plaintext": b"plain"}

        def encrypt(self, KeyId, Plaintext):
            return {"CiphertextBlob": b"abc"}

    boto3 = types.SimpleNamespace(client=lambda service, region_name=None: KMS())
    monkeypatch.setitem(__import__("sys").modules, "boto3", boto3)
    monkeypatch.setenv("ENC_MYKEY", base64.b64encode(b"cipher").decode())

    kb = AWSKMSBackend("us-east-1", "kid")
    assert kb.read("MYKEY") == "plain"
    kb.write("NEWKEY", "value")
    assert "ENC_NEWKEY" in __import__("os").environ
