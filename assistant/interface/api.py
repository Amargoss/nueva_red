from __future__ import annotations

from dataclasses import asdict, is_dataclass
import time
from typing import Any

from assistant.governance.authz import AccessContext
from assistant.interface.auth import OIDCAuthenticator
from assistant.scalability.rate_limit import SlidingWindowRateLimiter

try:
    from fastapi import FastAPI, HTTPException, Request
    from fastapi.responses import JSONResponse
except Exception:  # pragma: no cover
    FastAPI = None
    HTTPException = Exception
    Request = object
    JSONResponse = object


def _serialize(obj: Any) -> Any:
    if is_dataclass(obj):
        return asdict(obj)
    if isinstance(obj, list):
        return [_serialize(x) for x in obj]
    if isinstance(obj, dict):
        return {k: _serialize(v) for k, v in obj.items()}
    return obj


def build_api(run_query):
    if FastAPI is None:
        raise RuntimeError("FastAPI is required for API mode. Install dependencies first.")

    app = FastAPI(title="AVI08 Assistant API", version="1.0.0", openapi_url="/api/v1/openapi.json")
    limiter = SlidingWindowRateLimiter(per_minute=300)
    authenticator = OIDCAuthenticator()

    @app.middleware("http")
    async def request_context(request: Request, call_next):
        request_id = request.headers.get("x-request-id") or f"req-{int(time.time() * 1000)}"
        request.state.request_id = request_id

        if request.url.path in {"/api/v1/health", "/api/v1/openapi.json", "/docs", "/redoc"}:
            response = await call_next(request)
            response.headers["x-request-id"] = request_id
            return response

        try:
            claims = authenticator.validate(request.headers.get("authorization"))
            request.state.access = AccessContext(
                user_id=claims.sub,
                tenant_id=claims.tenant,
                roles=claims.roles or ["viewer"],
                attributes=claims.raw,
            )
        except PermissionError as exc:
            return JSONResponse(status_code=401, content={"error": {"code": "unauthorized", "message": str(exc)}})

        response = await call_next(request)
        response.headers["x-request-id"] = request_id
        return response

    @app.exception_handler(Exception)
    async def handle_error(_: Request, exc: Exception):
        return JSONResponse(status_code=500, content={"error": {"code": "internal_error", "message": str(exc)}})

    @app.get("/api/v1/health")
    def health():
        return {"status": "ok", "service": "assistant-api", "version": "1.0.0"}

    @app.get("/api/v1/diagnostics")
    def diagnostics():
        return {"uptime": "online", "checks": {"orchestrator": "ok", "skills": "ok"}}

    @app.post("/api/v1/query")
    def query(payload: dict, request: Request):
        page = int(payload.get("page", 1))
        page_size = min(int(payload.get("page_size", 25)), 100)
        key = f"{request.state.access.tenant_id}:{request.state.access.user_id}"
        if not limiter.allow(key):
            raise HTTPException(status_code=429, detail={"code": "rate_limited", "message": "Try again later"})

        result = run_query(payload.get("query", ""), access=request.state.access)
        serialized = _serialize(result)
        return {
            "data": serialized,
            "meta": {"page": page, "page_size": page_size, "request_id": request.state.request_id},
        }

    @app.get("/api/v1/admin/tenants")
    def list_tenants(request: Request):
        if "admin" not in request.state.access.roles:
            raise HTTPException(status_code=403, detail={"code": "forbidden", "message": "admin scope required"})
        return {"tenants": ["default"]}

    return app
