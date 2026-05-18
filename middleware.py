import time
import json
import uuid
import logging
from datetime import datetime, timezone
from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger("enhanced_observability_logger")
logging.basicConfig(level=logging.INFO, format="%(message)s")


class ObservabilityMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.perf_counter()
        correlation_id = request.headers.get("X-Correlation-ID", str(uuid.uuid4()))
        request_timestamp = datetime.now(timezone.utc).isoformat()

        log_payload = {
            "timestamp": request_timestamp,
            "correlation_id": correlation_id,
            "network": {
                "client_ip": request.client.host if request.client else "unknown",
                "client_port": request.client.port if request.client else None,
                "scheme": request.url.scheme,
                "http_version": request.scope.get("http_version", "1.1")
            },
            "request": {
                "method": request.method,
                "path": str(request.url.path),
                "query_params": dict(request.query_params),
                "content_type": request.headers.get("content-type", "none")
            },
            "security": {
                "has_authorization_token": "authorization" in request.headers,
                "has_cookie_context": "cookie" in request.headers
            },
            "client_device": {
                "user_agent": request.headers.get("user-agent", "unknown"),
                "accept_language": request.headers.get("accept-language", "unknown")
            }
        }

        try:
            response = await call_next(request)
            duration_ms = (time.perf_counter() - start_time) * 1000

            log_payload.update({
                "response": {
                    "status_code": response.status_code,
                    "content_length_bytes": response.headers.get("content-length"),
                    "content_type": response.headers.get("content-type", "none")
                },
                "telemetry": {
                    "duration_ms": round(duration_ms, 2),
                    "execution_status": "SUCCESS" if response.status_code < 400 else "API_ERROR"
                }
            })

            response.headers["X-Correlation-ID"] = correlation_id
            response.headers["X-Process-Time-MS"] = str(round(duration_ms, 2))

            logger.info(json.dumps(log_payload))
            return response

        except Exception as exc:
            duration_ms = (time.perf_counter() - start_time) * 1000

            log_payload.update({
                "response": {
                    "status_code": 500,
                    "content_length_bytes": None,
                    "content_type": "application/json"
                },
                "telemetry": {
                    "duration_ms": round(duration_ms, 2),
                    "execution_status": "CRITICAL_EXCEPTION"
                },
                "exception_details": {
                    "type": exc.__class__.__name__,
                    "message": str(exc)
                }
            })

            logger.error(json.dumps(log_payload))

            return JSONResponse(
                status_code=500,
                content={
                    "detail": "Internal Server Error",
                    "correlation_id": correlation_id
                },
                headers={
                    "X-Correlation-ID": correlation_id,
                    "X-Process-Time-MS": str(round(duration_ms, 2))
                }
            )