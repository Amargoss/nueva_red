from __future__ import annotations

import base64
import os
import time
from typing import Protocol


class SecretBackend(Protocol):
    def read(self, key: str) -> str | None: ...
    def write(self, key: str, value: str) -> None: ...


class EnvBackend:
    def read(self, key: str) -> str | None:
        return os.getenv(key)

    def write(self, key: str, value: str) -> None:
        os.environ[key] = value


class VaultBackend:
    def __init__(self, url: str, token: str, mount: str = "secret") -> None:
        self.url = url.rstrip("/")
        self.token = token
        self.mount = mount

    def read(self, key: str) -> str | None:
        import requests

        path = f"{self.url}/v1/{self.mount}/data/{key}"
        resp = requests.get(path, headers={"X-Vault-Token": self.token}, timeout=5)
        if resp.status_code >= 400:
            return None
        body = resp.json()
        return body.get("data", {}).get("data", {}).get("value")

    def write(self, key: str, value: str) -> None:
        import requests

        path = f"{self.url}/v1/{self.mount}/data/{key}"
        resp = requests.post(path, headers={"X-Vault-Token": self.token}, json={"data": {"value": value}}, timeout=5)
        resp.raise_for_status()


class AWSKMSBackend:
    def __init__(self, region: str, kms_key_id: str) -> None:
        self.region = region
        self.kms_key_id = kms_key_id

    def read(self, key: str) -> str | None:
        # expects encrypted values in env var: ENC_<KEY>
        import boto3

        encrypted_b64 = os.getenv(f"ENC_{key}")
        if not encrypted_b64:
            return None
        kms = boto3.client("kms", region_name=self.region)
        decrypted = kms.decrypt(CiphertextBlob=base64.b64decode(encrypted_b64))
        return decrypted["Plaintext"].decode("utf-8")

    def write(self, key: str, value: str) -> None:
        import boto3

        kms = boto3.client("kms", region_name=self.region)
        encrypted = kms.encrypt(KeyId=self.kms_key_id, Plaintext=value.encode("utf-8"))
        os.environ[f"ENC_{key}"] = base64.b64encode(encrypted["CiphertextBlob"]).decode("utf-8")


class SecretsManager:
    """Enterprise secrets abstraction with Env, Vault, and AWS KMS backends."""

    def __init__(self) -> None:
        self._rotations: dict[str, float] = {}
        provider = os.getenv("SECRETS_PROVIDER", "env").lower()
        if provider == "vault":
            self.backend: SecretBackend = VaultBackend(
                os.getenv("VAULT_ADDR", "http://127.0.0.1:8200"),
                os.getenv("VAULT_TOKEN", ""),
                os.getenv("VAULT_MOUNT", "secret"),
            )
        elif provider == "aws_kms":
            self.backend = AWSKMSBackend(
                os.getenv("AWS_REGION", "us-east-1"),
                os.getenv("AWS_KMS_KEY_ID", ""),
            )
        else:
            self.backend = EnvBackend()

    def get(self, key: str) -> str | None:
        return self.backend.read(key)

    def rotate(self, key: str, value: str) -> None:
        self.backend.write(key, value)
        self._rotations[key] = time.time()

    def last_rotated(self, key: str) -> float | None:
        return self._rotations.get(key)
