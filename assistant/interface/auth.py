from __future__ import annotations

from dataclasses import dataclass
import json
import os
from typing import Any
from urllib.request import urlopen

try:
    import jwt
except ImportError:  # pragma: no cover
    jwt = None


@dataclass
class AuthClaims:
    sub: str
    tenant: str
    roles: list[str]
    raw: dict[str, Any]


class OIDCAuthenticator:
    """OIDC/JWT validator with JWKS support.

    Required env vars:
    - OIDC_ISSUER
    - OIDC_AUDIENCE
    - OIDC_JWKS_URL (optional; derived from issuer if omitted)
    """

    def __init__(self) -> None:
        self.issuer = os.getenv("OIDC_ISSUER", "")
        self.audience = os.getenv("OIDC_AUDIENCE", "avi08-assistant")
        self.jwks_url = os.getenv("OIDC_JWKS_URL", "")
        self.allow_insecure_dev = os.getenv("ALLOW_INSECURE_DEV_AUTH", "false").lower() == "true"

    def _derive_jwks_url(self) -> str:
        if self.jwks_url:
            return self.jwks_url
        if not self.issuer:
            return ""
        return self.issuer.rstrip("/") + "/.well-known/jwks.json"

    def _parse_dev_token(self, token: str) -> AuthClaims:
        parts = token.split("|")
        if len(parts) != 3:
            raise PermissionError("Invalid development token format")
        sub, tenant, roles = parts
        return AuthClaims(sub=sub, tenant=tenant, roles=roles.split(","), raw={"sub": sub, "tenant": tenant, "roles": roles.split(",")})

    def validate(self, auth_header: str | None) -> AuthClaims:
        if not auth_header or not auth_header.startswith("Bearer "):
            raise PermissionError("Missing Bearer token")

        token = auth_header.removeprefix("Bearer ").strip()

        if self.allow_insecure_dev and "|" in token:
            return self._parse_dev_token(token)

        if jwt is None:
            raise PermissionError("PyJWT dependency missing. Install requirements to enable OIDC validation.")

        jwks_url = self._derive_jwks_url()
        if not jwks_url:
            raise PermissionError("OIDC configuration missing (issuer/jwks)")

        try:
            jwks = json.loads(urlopen(jwks_url, timeout=5).read().decode("utf-8"))
            header = jwt.get_unverified_header(token)
            kid = header.get("kid")
            key = next((k for k in jwks.get("keys", []) if k.get("kid") == kid), None)
            if not key:
                raise PermissionError("No matching JWKS key")
            public_key = jwt.algorithms.RSAAlgorithm.from_jwk(json.dumps(key))
            payload = jwt.decode(
                token,
                public_key,
                algorithms=[header.get("alg", "RS256")],
                audience=self.audience,
                issuer=self.issuer or None,
            )
        except Exception as exc:
            raise PermissionError(f"Token validation failed: {exc}") from exc

        sub = payload.get("sub")
        tenant = payload.get("tenant") or payload.get("tid") or "default"
        roles = payload.get("roles") or payload.get("scope", "").split()
        if isinstance(roles, str):
            roles = [roles]
        if not sub:
            raise PermissionError("Token missing subject")
        return AuthClaims(sub=sub, tenant=tenant, roles=list(roles), raw=payload)
