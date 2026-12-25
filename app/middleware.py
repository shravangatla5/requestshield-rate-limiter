import logging

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.config import API_KEYS, EXEMPT_PATHS

# this logger prints into the uvicorn terminal
logger = logging.getLogger("uvicorn.error")


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, limiter, stats):
        super().__init__(app)
        self.limiter = limiter
        self.stats = stats

    async def dispatch(self, request: Request, call_next):
        path = request.url.path

        # 1. exempt paths and admin paths skip the limiter
        if path in EXEMPT_PATHS or path.startswith("/admin"):
            return await call_next(request)

        # 2. find out who the user is
        api_key = request.headers.get("X-API-Key")

        if api_key:
            if api_key not in API_KEYS:
                return JSONResponse(
                    status_code=401,
                    content={"error": "Unauthorized", "message": "Invalid API key"},
                )
            client_id = f"key:{api_key}"
            limit = API_KEYS[api_key]["limit"]
        else:
            ip = request.client.host if request.client else "unknown"
            client_id = f"ip:{ip}"
            limit = self.limiter.limit

        # 3. ask the limiter
        allowed, remaining, reset_in = self.limiter.check(client_id, limit)

        # 4. save the result in stats
        self.stats.record(client_id, allowed)

        # 5. too many requests -> log it and send 429
        if not allowed:
            logger.warning(f"BLOCKED {client_id} on {path} (retry in {reset_in}s)")
            return JSONResponse(
                status_code=429,
                content={
                    "error": "Too Many Requests",
                    "message": f"Rate limit exceeded. Try again in {reset_in} seconds.",
                },
                headers={
                    "Retry-After": str(reset_in),
                    "X-RateLimit-Limit": str(limit),
                    "X-RateLimit-Remaining": "0",
                },
            )

        # 6. allowed -> pass the request to the API
        response = await call_next(request)
        response.headers["X-RateLimit-Limit"] = str(limit)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        return response