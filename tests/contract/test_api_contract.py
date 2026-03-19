import importlib.util

import pytest


@pytest.mark.skipif(importlib.util.find_spec("fastapi") is None, reason="fastapi not installed")
def test_api_contract_has_versioned_routes():
    from assistant.interface.api import build_api

    app = build_api(lambda q, access=None: {"query": q})
    paths = set(app.openapi()["paths"].keys())
    assert "/api/v1/query" in paths
    assert "/api/v1/health" in paths
