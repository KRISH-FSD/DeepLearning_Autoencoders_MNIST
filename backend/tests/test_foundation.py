"""Integration tests for FastAPI foundation: health, middleware, CORS, and error envelopes."""

from pathlib import Path

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.intelligence.model_manager import ModelManager
from app.main import create_app


def test_liveness_and_openapi_accessible():
    settings = Settings(MODEL_PATH="nonexistent.h5")
    app = create_app(settings=settings, load_model_on_startup=False)
    with TestClient(app) as client:
        live = client.get("/api/v1/health/live")
        assert live.status_code == 200
        assert live.json() == {"status": "alive"}
        assert "X-Request-ID" in live.headers
        assert "X-Process-Time-Ms" in live.headers

        openapi = client.get("/openapi.json")
        assert openapi.status_code == 200
        assert "/api/v1/health/live" in openapi.json()["paths"]


def test_readiness_returns_503_when_model_missing():
    settings = Settings(MODEL_PATH="missing_model.h5")
    manager = ModelManager(model_path=Path("missing_model.h5"))
    app = create_app(settings=settings, model_manager=manager, load_model_on_startup=True)
    with TestClient(app) as client:
        ready = client.get("/api/v1/health/ready")
        assert ready.status_code == 503
        body = ready.json()
        assert body["status"] == "not_ready"
        assert body["model_loaded"] is False


def test_readiness_returns_200_with_real_model():
    settings = Settings()
    app = create_app(settings=settings, load_model_on_startup=True)
    with TestClient(app) as client:
        ready = client.get("/api/v1/health/ready")
        assert ready.status_code == 200
        body = ready.json()
        assert body["status"] == "ready"
        assert body["model_loaded"] is True
        assert body["warmup_completed"] is True
        assert body["input_shape"] == [28, 28, 1]
        assert body["output_shape"] == [28, 28, 1]


def test_unhandled_error_hides_stack_trace_and_rate_limit_applies():
    settings = Settings(RATE_LIMIT_PER_MINUTE=3)
    app = create_app(settings=settings, load_model_on_startup=False)

    @app.get("/api/v1/boom")
    async def boom():
        raise RuntimeError("sensitive internal detail")

    with TestClient(app, raise_server_exceptions=False) as client:
        res = client.get("/api/v1/boom")
        assert res.status_code == 500
        payload = res.json()
        assert payload["error"]["code"] == "INTERNAL_SERVER_ERROR"
        assert "sensitive internal detail" not in res.text
        assert "Traceback" not in res.text

        # Next two requests hit rate limit (limit=3, boom was #1)
        client.get("/api/v1/not-a-route")
        client.get("/api/v1/not-a-route")
        limited = client.get("/api/v1/not-a-route")
        assert limited.status_code == 429
        assert limited.json()["error"]["code"] == "RATE_LIMIT_EXCEEDED"
