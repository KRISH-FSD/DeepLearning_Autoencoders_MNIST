"""Pure image restoration evaluation metrics (MSE, MAE, PSNR, SSIM) and error histograms."""

from typing import Any

import numpy as np
from skimage.metrics import peak_signal_noise_ratio, structural_similarity

from app.core.exceptions import ValidationDomainError

MAX_FINITE_PSNR = 100.0


def _to_2d_plane(tensor: np.ndarray) -> np.ndarray:
    arr = np.asarray(tensor, dtype=np.float32)
    if arr.shape == (1, 28, 28, 1):
        plane = arr[0, :, :, 0]
    elif arr.shape == (28, 28):
        plane = arr
    else:
        raise ValidationDomainError(f"Expected (1, 28, 28, 1) or (28, 28) tensor, got {arr.shape}.")
    if not np.isfinite(plane).all():
        raise ValidationDomainError("Evaluation tensor contains non-finite values.")
    return np.clip(plane, 0.0, 1.0)


def compute_pair_metrics(reference: np.ndarray, candidate: np.ndarray) -> dict[str, float | bool]:
    """Compute MSE, MAE, PSNR, and SSIM between two [0.0, 1.0] tensors."""
    ref = _to_2d_plane(reference)
    cand = _to_2d_plane(candidate)

    diff = cand - ref
    mse = float(np.mean(diff ** 2))
    mae = float(np.mean(np.abs(diff)))

    exact_match = mse <= 1e-12
    if exact_match:
        psnr = MAX_FINITE_PSNR
    else:
        raw_psnr = float(peak_signal_noise_ratio(ref, cand, data_range=1.0))
        psnr = MAX_FINITE_PSNR if not np.isfinite(raw_psnr) else min(raw_psnr, MAX_FINITE_PSNR)

    raw_ssim = float(structural_similarity(ref, cand, data_range=1.0, win_size=7))
    ssim = 1.0 if exact_match else (0.0 if not np.isfinite(raw_ssim) else raw_ssim)

    return {
        "mse": round(mse, 6),
        "mae": round(mae, 6),
        "psnr": round(psnr, 3),
        "ssim": round(ssim, 4),
        "exact_match": exact_match,
    }


def compute_error_histogram(reference: np.ndarray, candidate: np.ndarray, *, bins: int = 8) -> list[dict[str, Any]]:
    """Compute pixel-level absolute residual error distribution across [0.0, 1.0]."""
    ref = _to_2d_plane(reference)
    cand = _to_2d_plane(candidate)
    abs_err = np.abs(cand - ref).ravel()
    counts, edges = np.histogram(abs_err, bins=bins, range=(0.0, 1.0))
    return [
        {
            "range": f"{edges[i]:.2f}-{edges[i + 1]:.2f}",
            "count": int(counts[i]),
        }
        for i in range(bins)
    ]


def evaluate_reconstruction(
    *,
    clean_reference: np.ndarray | None,
    noisy_input: np.ndarray,
    reconstructed: np.ndarray,
) -> dict[str, Any]:
    """Compute objective reference metrics (only when clean_reference exists) plus input delta."""
    input_delta = compute_pair_metrics(noisy_input, reconstructed)

    if clean_reference is None:
        return {
            "has_clean_reference": False,
            "noisy_vs_clean": None,
            "reconstructed_vs_clean": None,
            "improvement": None,
            "input_vs_output_delta": input_delta,
            "histogram_target": "input_vs_output_delta",
            "error_histogram": compute_error_histogram(noisy_input, reconstructed),
        }

    noisy_vs_clean = compute_pair_metrics(clean_reference, noisy_input)
    recon_vs_clean = compute_pair_metrics(clean_reference, reconstructed)

    noisy_mse = float(noisy_vs_clean["mse"])
    recon_mse = float(recon_vs_clean["mse"])
    mse_reduction_pct = (
        round(((noisy_mse - recon_mse) / noisy_mse) * 100.0, 2)
        if noisy_mse > 1e-12
        else 0.0
    )

    return {
        "has_clean_reference": True,
        "noisy_vs_clean": noisy_vs_clean,
        "reconstructed_vs_clean": recon_vs_clean,
        "improvement": {
            "mse_delta": round(recon_mse - noisy_mse, 6),
            "mse_reduction_pct": mse_reduction_pct,
            "psnr_gain_db": round(float(recon_vs_clean["psnr"]) - float(noisy_vs_clean["psnr"]), 3),
            "ssim_gain": round(float(recon_vs_clean["ssim"]) - float(noisy_vs_clean["ssim"]), 4),
        },
        "input_vs_output_delta": input_delta,
        "histogram_target": "reconstructed_vs_clean",
        "error_histogram": compute_error_histogram(clean_reference, reconstructed),
    }
