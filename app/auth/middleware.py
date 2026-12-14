"""HTTP middleware: JWT required except infrastructure whitelist."""

from __future__ import annotations

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from app.auth.security import TokenError, parse_access_token

WHITELIST_PREFIXES = (
    "/api/auth/login",
    "/api/auth/register",
    "/api/auth/refresh",
    "/api/parent/login",
    "/api/parent/register",
    "/health",
    "/docs",
    "/redoc",
    "/openapi.json",
)


def _is_whitelisted(path: str) -> bool:
    return any(path == p or path.startswith(p + "/") for p in WHITELIST_PREFIXES) or path in {
        "/docs",
        "/redoc",
        "/openapi.json",
        "/health",
    }


class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:  # type: ignore[no-untyped-def]
        path = request.url.path
        if not path.startswith("/api/") or _is_whitelisted(path):
            return await call_next(request)

        auth = request.headers.get("Authorization", "")
        if not auth.startswith("Bearer "):
            return JSONResponse({"detail": "AUTHENTICATION_REQUIRED"}, status_code=401)
        token = auth.removeprefix("Bearer ").strip()
        try:
            parse_access_token(token)
        except TokenError:
            return JSONResponse({"detail": "TOKEN_EXPIRED"}, status_code=401)
        return await call_next(request)
