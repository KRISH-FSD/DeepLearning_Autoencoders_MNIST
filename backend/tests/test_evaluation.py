"""Unit tests for evaluation metrics, zero-error safety, reference guards, and error heatmaps."""

import numpy as np
import pytest

from app.evaluation.heatmap import generate_error_heatmap_base64
from app.evaluation.metrics import compute_pair_metrics, evaluate_reconstruction


def test_identical_images_zero_mse_and_safe_psnr_ssim():
    img = np.zeros((1, 28, 28, 1), dtype=np.float32)
    img[0, 8:20, 10:18, 0] = 0.85

    metrics = compute_pair_metrics(img, img)
    assert metrics["mse"] == 0.0
    assert metrics["mae"] == 0.0
    assert metrics["psnr"] == 100.0
    assert metrics["ssim"] == 1.0
    assert metrics["exact_match"] is True


def test_evaluate_reconstruction_distinguishes_clean_ref_vs_missing_ref():
    clean = np.zeros((1, 28, 28, 1), dtype=np.float32)
    clean[0, 6:22, 12:16, 0] = 1.0
    noisy = np.clip(clean + 0.2, 0.0, 1.0)
    recon = np.clip(clean + 0.05, 0.0, 1.0)

    with_ref = evaluate_reconstruction(clean_reference=clean, noisy_input=noisy, reconstructed=recon)
    assert with_ref["has_clean_reference"] is True
    assert with_ref["reconstructed_vs_clean"]["mse"] < with_ref["noisy_vs_clean"]["mse"]
    assert with_ref["improvement"]["mse_reduction_pct"] > 0.0
    assert with_ref["improvement"]["psnr_gain_db"] > 0.0

    no_ref = evaluate_reconstruction(clean_reference=None, noisy_input=noisy, reconstructed=recon)
    assert no_ref["has_clean_reference"] is False
    assert no_ref["noisy_vs_clean"] is None
    assert no_ref["reconstructed_vs_clean"] is None
    assert no_ref["improvement"] is None
    assert no_ref["input_vs_output_delta"]["mse"] == pytest.approx(
        float(np.mean((recon - noisy) ** 2)), abs=1e-5
    )


def test_error_heatmap_generates_valid_png():
    a = np.zeros((1, 28, 28, 1), dtype=np.float32)
    b = np.full((1, 28, 28, 1), 0.5, dtype=np.float32)
    uri = generate_error_heatmap_base64(a, b)
    assert uri.startswith("data:image/png;base64,")
