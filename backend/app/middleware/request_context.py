"""Request correlation, timing, rate limiting, and structured exception handlers."""

import time
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.exceptions import AppError
from app.core.logging import get_logger, request_id_ctx
from app.core.security import InMemoryRateLimiter

logger = get_logger("reconstruct_ai.http")


def _build_error_payload(
    *,
    code: str,
    message: str,
    details: dict | None = None,
    request_id: str = "-",
) -> dict:
    return {
        "error": {
            "code": code,
            "message": message,
            "details": details or {},
            "request_id": request_id,
        }
    }


class RequestContextMiddleware(BaseHTTPMiddleware):
    """Assigns request IDs, enforces API rate limits, and logs request timing."""

    def __init__(self, app, rate_limiter: InMemoryRateLimiter, api_prefix: str = "/api/v1") -> None:
        super().__init__(app)
        self.rate_limiter = rate_limiter
        self.api_prefix = api_prefix

    async def dispatch(self, request: Request, call_next):
        req_id = request.headers.get("X-Request-ID") or f"req_{uuid4().hex[:12]}"
        request.state.request_id = req_id
        token = request_id_ctx.set(req_id)
        started = time.perf_counter()

        try:
            if request.url.path.startswith(self.api_prefix) and "/health/" not in request.url.path:
                client_host = request.client.host if request.client else "unknown"
                self.rate_limiter.check(client_host)

            response = await call_next(request)
        except AppError as exc:
            duration_ms = round((time.perf_counter() - started) * 1000.0, 2)
            logger.warning(
                "Request rejected by domain/security guard",
                extra={
                    "extra_fields": {
                        "method": request.method,
                        "path": request.url.path,
                        "status_code": exc.status_code,
                        "error_code": exc.code,
                        "duration_ms": duration_ms,
                    }
                },
            )
            response = JSONResponse(
                status_code=exc.status_code,
                content=_build_error_payload(
                    code=exc.code,
                    message=exc.message,
                    details=exc.details,
                    request_id=req_id,
                ),
            )
        finally:
            request_id_ctx.reset(token)

        duration_ms = round((time.perf_counter() - started) * 1000.0, 2)
        response.headers["X-Request-ID"] = req_id
        response.headers["X-Process-Time-Ms"] = str(duration_ms)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        logger.info(
            "HTTP request completed",
            extra={
                "extra_fields": {
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": response.status_code,
                    "duration_ms": duration_ms,
                }
            },
        )
        return response


def register_exception_handlers(app: FastAPI) -> None:
    """Register global JSON error handlers without exposing stack traces."""

    @app.exception_handler(AppError)
    async def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
        req_id = getattr(request.state, "request_id", "-")
        logger.warning(
            exc.message,
            extra={"extra_fields": {"error_code": exc.code, "status_code": exc.status_code}},
        )
        return JSONResponse(
            status_code=exc.status_code,
            content=_build_error_payload(
                code=exc.code,
                message=exc.message,
                details=exc.details,
                request_id=req_id,
            ),
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
        req_id = getattr(request.state, "request_id", "-")
        errors = [
            {"loc": list(err.get("loc", [])), "msg": err.get("msg", "Invalid field")}
            for err in exc.errors()
        ]
        return JSONResponse(
            status_code=422,
            content=_build_error_payload(
                code="REQUEST_VALIDATION_ERROR",
                message="Request validation failed.",
                details={"errors": errors},
                request_id=req_id,
            ),
        )

    @app.exception_handler(HTTPException)
    async def handle_http_exception(request: Request, exc: HTTPException) -> JSONResponse:
        req_id = getattr(request.state, "request_id", "-")
        return JSONResponse(
            status_code=exc.status_code,
            content=_build_error_payload(
                code="HTTP_ERROR",
                message=str(exc.detail),
                request_id=req_id,
            ),
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
        req_id = getattr(request.state, "request_id", "-")
        logger.exception("Unhandled internal error", exc_info=exc)
        return JSONResponse(
            status_code=500,
            content=_build_error_payload(
                code="INTERNAL_SERVER_ERROR",
                message="An unexpected internal error occurred.",
                request_id=req_id,
            ),
        )
