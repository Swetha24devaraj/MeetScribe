"""Request/response logging middleware for the FastAPI application."""

import time

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from src.app_logging.logger import get_logger

logger = get_logger("controller")


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware that logs incoming requests and outgoing responses with timing."""

    async def dispatch(self, request: Request, call_next) -> Response:
        start_time = time.time()
        logger.info(f"Request: {request.method} {request.url.path}")

        response = await call_next(request)

        duration_ms = int((time.time() - start_time) * 1000)
        logger.info(f"Response: {response.status_code} ({duration_ms}ms)")

        return response
