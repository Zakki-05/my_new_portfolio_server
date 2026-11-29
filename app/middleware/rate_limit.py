"""Rate-limiting middleware using in-memory sliding window."""
import time
from collections import defaultdict, deque

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.config import settings


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
        self._windows: dict[str, deque] = defaultdict(deque)

    def _get_client_id(self, request: Request) -> str:
        forwarded = request.headers.get("X-Forwarded-For", "")
        ip = forwarded.split(",")[0].strip() if forwarded else (request.client.host if request.client else "unknown")
        return ip

    def _check_limit(self, key: str, limit: int, window: int = 60) -> bool:
        now = time.time()
        dq = self._windows[key]
        while dq and dq[0] < now - window:
            dq.popleft()
        if len(dq) >= limit:
            return False
        dq.append(now)
        return True

    async def dispatch(self, request: Request, call_next):
        path = request.url.path
        client_id = self._get_client_id(request)

        # Stricter limits for sensitive endpoints
        if path.endswith("/contact"):
            limit = settings.contact_rate_limit_per_minute
        elif path.endswith("/chat"):
            limit = settings.chat_rate_limit_per_minute
        else:
            limit = settings.rate_limit_per_minute

        key = f"{client_id}:{path}"
        if not self._check_limit(key, limit):
            return Response(
                content='{"detail":"Too many requests. Please slow down.","status":429}',
                status_code=429,
                media_type="application/json",
                headers={"Retry-After": "60"},
            )

        return await call_next(request)
