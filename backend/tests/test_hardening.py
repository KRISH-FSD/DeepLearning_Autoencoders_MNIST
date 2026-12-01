"""Phase 9 hardening tests: security headers, production CORS, concurrency, and edge cases."""

from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.evaluation.metrics import compute_pair_metrics
from app.main import create_app


def test_security_headers_and_production_cors_validation():
    with pytest.raises(ValueError, match="Wildcard"):
        Settings(APP_ENV="production", CORS_ORIGINS="*")

    app = create_app(settings=Settings(), load_model_on_startup=False)
    with TestClient(app) as client:
        res = client.get("/api/v1/health/live")
        assert res.status_code == 200
        assert res.headers["X-Content-Type-Options"] == "nosniff"
        assert res.headers["X-Frame-Options"] == "DENY"
        assert res.headers["Referrer-Policy"] == "strict-origin-when-cross-origin"
        assert "Permissions-Policy" in res.headers


def test_concurrent_reconstruct_requests_succeed_consistently():
    app = create_app(settings=Settings(RATE_LIMIT_PER_MINUTE=100), load_model_on_startup=True)
    with TestClient(app) as client:
        def _call(idx: int):
            return client.post(
                "/api/v1/reconstruct",
                data={
                    "sample_id": f"mnist_test_{idx % 5}",
                    "noise_enabled": "true",
                    "noise_type": "gaussian",
                    "intensity": "0.2",
                    "seed": "42",
                },
            )

        with ThreadPoolExecutor(max_workers=4) as pool:
            responses = list(pool.map(_call, range(6)))

        assert all(r.status_code == 200 for r in responses)
        assert all(r.json()["reconstructed_base64"].startswith("data:image/png;base64,") for r in responses)


def test_blank_all_zero_tensor_metrics_remain_finite():
    zeros = np.zeros((1, 28, 28, 1), dtype=np.float32)
    metrics = compute_pair_metrics(zeros, zeros)
    assert metrics["mse"] == 0.0
    assert metrics["psnr"] == 100.0
    assert metrics["ssim"] == 1.0
