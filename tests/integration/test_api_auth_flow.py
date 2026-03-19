import importlib.util

import pytest


@pytest.mark.skipif(importlib.util.find_spec("fastapi") is None, reason="fastapi not installed")
def test_api_requires_auth_header(monkeypatch):
    monkeypatch.setenv("ALLOW_INSECURE_DEV_AUTH", "true")
    from fastapi.testclient import TestClient
    from assistant.interface.api import build_api

    app = build_api(lambda q, access=None: {"query": q})
    client = TestClient(app)
    resp = client.post("/api/v1/query", json={"query": "hi"})
    assert resp.status_code == 401


@pytest.mark.skipif(importlib.util.find_spec("fastapi") is None, reason="fastapi not installed")
def test_api_accepts_dev_bearer(monkeypatch):
    monkeypatch.setenv("ALLOW_INSECURE_DEV_AUTH", "true")
    from fastapi.testclient import TestClient
    from assistant.interface.api import build_api

    app = build_api(lambda q, access=None: {"query": q, "tenant": access.tenant_id})
    client = TestClient(app)
    resp = client.post(
        "/api/v1/query",
        json={"query": "hi"},
        headers={"Authorization": "Bearer alice|default|admin"},
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["tenant"] == "default"
