# auth_middleware.py
import json
import time
from typing import List, Optional

import httpx
from config import settings
from fastapi import Request
from fastapi.responses import JSONResponse
from jose import JWTError, jwt
from starlette.middleware.base import BaseHTTPMiddleware

# --- CONFIG: change these to your values ---
JWKS_URL = "https://<YOUR_AUTH_SERVER>/.well-known/jwks.json"  # or the provider JWKS
EXPECTED_AUDIENCE = "http://localhost:8765/mcp/"  # must match token 'aud'
REQUIRED_SCOPES = ["news:read"]  # example default
RESOURCE_METADATA_URL = "http://localhost:8765/.well-known/oauth-protected-resource/mcp"
AUTHORIZATION_SERVER = settings.SCALEKIT_AUTHORIZATION_SERVERS
# ------------------------------------------

_jwks_cache = {"keys": None, "fetched_at": 0, "ttl": 60 * 60}  # 1 hour cache


async def fetch_jwks():
    if _jwks_cache["keys"] and (
        time.time() - _jwks_cache["fetched_at"] < _jwks_cache["ttl"]
    ):
        return _jwks_cache["keys"]
    async with httpx.AsyncClient() as client:
        r = await client.get(JWKS_URL, timeout=10)
        r.raise_for_status()
        jwks = r.json()
    _jwks_cache.update({"keys": jwks, "fetched_at": time.time()})
    return jwks


def scopes_in_token(claims: dict, required: List[str]) -> bool:
    scope_claim = claims.get("scope") or claims.get("scp") or ""
    token_scopes = set(scope_claim.split())
    return set(required).issubset(token_scopes)


class MCPAuthMiddleware(BaseHTTPMiddleware):
    """
    FastAPI middleware to validate Bearer tokens using JWKS and return PRM on failure.
    """

    async def dispatch(self, request: Request, call_next):
        # allow unauthenticated discovery endpoints
        if request.url.path.startswith("/.well-known/"):
            return await call_next(request)

        auth_header = request.headers.get("authorization") or request.headers.get(
            "Authorization"
        )
        if not auth_header or not auth_header.lower().startswith("bearer "):
            return self._permission_required_response("Missing Authorization header")

        token = auth_header.split(" ", 1)[1].strip()
        try:
            jwks = await fetch_jwks()
            # try to decode with jose; jose will pick keys based on token header.kid
            claims = jwt.decode(
                token, jwks, algorithms=["RS256"], audience=EXPECTED_AUDIENCE
            )
            # check expiry is handled by jose; now check scopes
            if not scopes_in_token(claims, REQUIRED_SCOPES):
                return self._permission_required_response(
                    "Missing scopes", scopes=REQUIRED_SCOPES
                )
            # token valid — optionally attach claims to request.state for handlers
            request.state.token_claims = claims
            return await call_next(request)

        except JWTError as e:
            # JWT signature/validation error, expired, audience mismatch, etc.
            return self._permission_required_response(
                f"Token validation failed: {str(e)}"
            )

        except httpx.HTTPError as e:
            return JSONResponse(
                {"error": "server_error", "error_description": "Failed to fetch JWKS"},
                status_code=500,
            )

    def _permission_required_response(
        self, message: str, scopes: Optional[List[str]] = None
    ):
        # MCP-style Permission Request Manifest (example)
        body = {
            "type": "permission_required",
            "authorization_server": AUTHORIZATION_SERVER,
            "scopes": scopes or REQUIRED_SCOPES,
            "message": message,
        }
        headers = {
            # include a Resource Metadata link for discovery by clients (optional)
            "WWW-Authenticate": f'Bearer realm="OAuth", resource_metadata="{RESOURCE_METADATA_URL}"'
        }
        return JSONResponse(status_code=401, content=body, headers=headers)
