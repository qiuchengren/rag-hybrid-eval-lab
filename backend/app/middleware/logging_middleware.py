from __future__ import annotations

import logging
import time

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

from app.services.observability.metrics import metrics_registry

logger = logging.getLogger('rag.api')


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start = time.perf_counter()
        status_code = 500
        try:
            response = await call_next(request)
            status_code = response.status_code
            return response
        finally:
            elapsed_ms = (time.perf_counter() - start) * 1000
            is_error = status_code >= 500
            metrics_registry.record(request.url.path, is_error=is_error)
            logger.info('request path=%s method=%s status=%s duration_ms=%.2f', request.url.path, request.method, status_code, elapsed_ms)
