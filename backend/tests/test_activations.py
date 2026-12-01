"""Tests for Phase 7 real activation extraction and /api/v1/activations."""

from pathlib import Path

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.intelligence.model_manager import ModelManager
from app.main import create_app


def test_activations_bottleneck_and_input_dependence():
    app = create_app(settings=Settings(), load_model_on_startup=True)
    with TestClient(app) as client:
        res_a = client.post(
            "/api/v1/activations",
            data={
                "sample_id": "mnist_test_0",
                "layer_name": "max_pooling2d_3",
                "noise_enabled": "false",
            },
        )
        assert res_a.status_code == 200
        body_a = res_a.json()
        assert body_a["layer_name"] == "max_pooling2d_3"
        assert body_a["stage"] == "bottleneck"
        assert body_a["output_shape"] == [7, 7, 8]
        assert body_a["channel_count"] == 8
        assert body_a["returned_channels"] == 8
        assert len(body_a["channels"]) == 8
        assert body_a["channels"][0]["map_base64"].startswith("data:image/png;base64,")

        # Different digit input yields different real activations
        res_b = client.post(
            "/api/v1/activations",
            data={
                "sample_id": "mnist_test_7",
                "layer_name": "max_pooling2d_3",
                "noise_enabled": "false",
            },
        )
        assert res_b.status_code == 200
        assert res_b.json()["channels"] != body_a["channels"]


def test_activations_bounded_channels_and_invalid_layer_error():
    app = create_app(settings=Settings(), load_model_on_startup=True)
    with TestClient(app) as client:
        bounded = client.post(
            "/api/v1/activations",
            data={
                "sample_id": "mnist_test_1",
                "layer_name": "conv2d_5",
                "max_channels": "8",
            },
        )
        assert bounded.status_code == 200
        b_body = bounded.json()
        assert b_body["channel_count"] == 32
        assert b_body["returned_channels"] == 8
        assert b_body["truncated"] is True

        missing_layer = client.post(
            "/api/v1/activations",
            data={
                "sample_id": "mnist_test_1",
                "layer_name": "nonexistent_layer",
            },
        )
        assert missing_layer.status_code == 404
        assert missing_layer.json()["error"]["code"] == "NOT_FOUND"


def test_activations_returns_503_when_model_unavailable():
    manager = ModelManager(model_path=Path("missing.h5"))
    app = create_app(settings=Settings(), model_manager=manager, load_model_on_startup=True)
    with TestClient(app) as client:
        res = client.post(
            "/api/v1/activations",
            data={"sample_id": "mnist_test_0", "layer_name": "max_pooling2d_3"},
        )
        assert res.status_code == 503
        assert res.json()["error"]["code"] == "MODEL_NOT_READY"
