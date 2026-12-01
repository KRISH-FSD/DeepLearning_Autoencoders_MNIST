"""FastAPI application factory and lifespan management for Reconstruct AI."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_v1_router
from app.core.config import Settings, get_settings
from app.core.logging import configure_logging, get_logger
from app.core.security import InferenceConcurrencyLimiter, InMemoryRateLimiter
from app.intelligence.model_manager import ModelManager
from app.middleware.request_context import (
    RequestContextMiddleware,
    register_exception_handlers,
)

logger = get_logger("reconstruct_ai.main")


def create_app(
    settings: Settings | None = None,
    model_manager: ModelManager | None = None,
    *,
    load_model_on_startup: bool = True,
) -> FastAPI:
    """Construct and configure the FastAPI application instance."""
    cfg = settings or get_settings()
    configure_logging(cfg.LOG_LEVEL)

    rate_limiter = InMemoryRateLimiter(max_requests=cfg.RATE_LIMIT_PER_MINUTE)
    concurrency_limiter = InferenceConcurrencyLimiter(max_concurrent=cfg.MAX_CONCURRENT_INFERENCE)

    @asynccontextmanager
    async def lifespan(application: FastAPI):
        logger.info("Starting Reconstruct AI backend", extra={"extra_fields": {"env": cfg.APP_ENV}})
        manager = model_manager or ModelManager(model_path=cfg.resolve_path(cfg.MODEL_PATH))
        if load_model_on_startup and not manager.is_ready:
            manager.load_and_warmup()
        application.state.model_manager = manager
        application.state.settings = cfg
        application.state.rate_limiter = rate_limiter
        application.state.concurrency_limiter = concurrency_limiter
        yield
        logger.info("Shutting down Reconstruct AI backend")

    application = FastAPI(
        title=cfg.APP_NAME,
        version=cfg.APP_VERSION,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=cfg.CORS_ORIGINS,
        allow_credentials=False,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["*"],
    )
    application.add_middleware(
        RequestContextMiddleware,
        rate_limiter=rate_limiter,
        api_prefix=cfg.API_V1_PREFIX,
    )
    register_exception_handlers(application)
    application.include_router(api_v1_router, prefix=cfg.API_V1_PREFIX)
    return application


app = create_app()
