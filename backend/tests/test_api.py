"""End-to-end integration tests for Phase 4 REST APIs using real model inference."""

import io
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image, ImageDraw

from app.core.config import Settings
from app.intelligence.model_manager import ModelManager
from app.main import create_app


def _sample_digit_png_bytes() -> bytes:
    img = Image.new("L", (64, 64), color=0)
    draw = ImageDraw.Draw(img)
    draw.ellipse([18, 12, 46, 52], outline=255, width=6)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_samples_and_model_info_endpoints():
    app = create_app(settings=Settings(), load_model_on_startup=True)
    with TestClient(app) as client:
        samples_res = client.get("/api/v1/samples")
        assert samples_res.status_code == 200
        samples = samples_res.json()["samples"]
        assert len(samples) == 10
        assert samples[0]["id"] == "mnist_test_0"
        assert samples[0]["preview_base64"].startswith("data:image/png;base64,")

        info_res = client.get("/api/v1/model-info")
        assert info_res.status_code == 200
        info = info_res.json()
        assert info["model_name"] == "Auto_digit_encoder.h5"
        assert info["total_params"] == 5841
        assert info["bottleneck_layer"] == "max_pooling2d_3"
        assert info["bottleneck_shape"] == [7, 7, 8]
        assert len(info["layers"]) == 9


def test_noise_preview_matches_reconstruct_exact_input():
    app = create_app(settings=Settings(), load_model_on_startup=True)
    with TestClient(app) as client:
        noise_res = client.post(
            "/api/v1/noise",
            data={
                "sample_id": "mnist_test_3",
                "noise_type": "gaussian",
                "intensity": "0.2",
                "seed": "42",
            },
        )
        assert noise_res.status_code == 200
        noise_body = noise_res.json()
        assert noise_body["seed"] == 42
        assert noise_body["experimental_mode"] is False

        recon_res = client.post(
            "/api/v1/reconstruct",
            data={
                "sample_id": "mnist_test_3",
                "noise_enabled": "true",
                "noise_type": "gaussian",
                "intensity": "0.2",
                "seed": "42",
            },
        )
        assert recon_res.status_code == 200
        recon_body = recon_res.json()
        # Exact corrupted image previewed by user equals exact corrupted input passed to inference
        assert recon_body["corrupted_base64"] == noise_body["corrupted_base64"]
        assert recon_body["preprocessed_base64"] == noise_body["preprocessed_base64"]
        assert recon_body["reconstructed_base64"].startswith("data:image/png;base64,")
        assert recon_body["input_shape"] == [28, 28, 1]
        assert recon_body["output_shape"] == [28, 28, 1]
        assert recon_body["timing"]["inference_ms"] >= 0.0
        assert recon_body["has_clean_reference"] is True
        assert recon_body["evaluation_metrics"]["has_clean_reference"] is True
        assert recon_body["evaluation_metrics"]["reconstructed_vs_clean"] is not None
        assert recon_body["evaluation_metrics"]["noisy_vs_clean"] is not None
        assert recon_body["error_heatmap_base64"].startswith("data:image/png;base64,")
        assert recon_body["heatmap_target"] == "reconstructed_vs_clean"

        # Passing exact previewed noisy image directly with noise_enabled=false preserves it
        direct_res = client.post(
            "/api/v1/reconstruct",
            data={
                "image_base64": noise_body["corrupted_base64"],
                "noise_enabled": "false",
                "invert": "false",
            },
        )
        assert direct_res.status_code == 200
        direct_body = direct_res.json()
        assert direct_body["corrupted_base64"] == noise_body["corrupted_base64"]
        assert direct_body["has_clean_reference"] is False
        assert direct_body["evaluation_metrics"]["reconstructed_vs_clean"] is None
        assert direct_body["heatmap_target"] == "input_vs_output_delta"
        assert "No clean ground-truth reference image" in direct_body["reference_notice"]

        bench_res = client.get("/api/v1/benchmarks")
        assert bench_res.status_code == 200
        bench = bench_res.json()
        assert len(bench["training_history"]) == 20
        assert len(bench["noise_sweep"]) == 6


def test_multipart_upload_and_error_handling():
    app = create_app(settings=Settings(MAX_UPLOAD_BYTES=2048), load_model_on_startup=True)
    with TestClient(app) as client:
        valid_png = _sample_digit_png_bytes()
        ok = client.post(
            "/api/v1/reconstruct",
            files={"file": ("digit.png", valid_png, "image/png")},
            data={"noise_enabled": "true", "intensity": "0.2", "seed": "7"},
        )
        assert ok.status_code == 200
        assert ok.json()["reconstructed_base64"].startswith("data:image/png;base64,")

        # Invalid file format (SVG)
        bad_svg = client.post(
            "/api/v1/reconstruct",
            files={"file": ("evil.svg", b"<svg></svg>", "image/svg+xml")},
        )
        assert bad_svg.status_code == 415
        assert bad_svg.json()["error"]["code"] == "UNSUPPORTED_MEDIA_TYPE"

        # Oversized payload (> 2048 bytes)
        huge_raw = b"\x89PNG\r\n\x1a\n" + (b"0" * 2500)
        too_big = client.post(
            "/api/v1/reconstruct",
            files={"file": ("big.png", huge_raw, "image/png")},
        )
        assert too_big.status_code == 413
        assert too_big.json()["error"]["code"] == "PAYLOAD_TOO_LARGE"

        # Invalid noise intensity
        bad_param = client.post(
            "/api/v1/noise",
            data={"sample_id": "mnist_test_1", "intensity": "2.5"},
        )
        assert bad_param.status_code == 422
        assert bad_param.json()["error"]["code"] == "VALIDATION_ERROR"

        # Missing sample
        missing = client.post(
            "/api/v1/reconstruct",
            data={"sample_id": "mnist_test_99"},
        )
        assert missing.status_code == 404
        assert missing.json()["error"]["code"] == "NOT_FOUND"


def test_reconstruct_and_model_info_return_503_when_model_unavailable():
    manager = ModelManager(model_path=Path("nonexistent_model.h5"))
    app = create_app(settings=Settings(), model_manager=manager, load_model_on_startup=True)
    with TestClient(app) as client:
        info = client.get("/api/v1/model-info")
        assert info.status_code == 503
        assert info.json()["error"]["code"] == "MODEL_NOT_READY"

        recon = client.post("/api/v1/reconstruct", data={"sample_id": "mnist_test_0"})
        assert recon.status_code == 503
        assert recon.json()["error"]["code"] == "MODEL_NOT_READY"
