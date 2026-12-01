"""Schemas for verified training history and test benchmark endpoints."""

from typing import Any

from pydantic import BaseModel


class EpochHistoryItem(BaseModel):
    epoch: int
    loss: float
    val_loss: float


class NoiseSweepPoint(BaseModel):
    intensity: float
    noisy_mse: float
    reconstructed_mse: float
    noisy_mae: float
    reconstructed_mae: float
    noisy_psnr: float
    reconstructed_psnr: float
    noisy_ssim: float
    reconstructed_ssim: float


class BenchmarksResponse(BaseModel):
    model_name: str
    model_version: str
    checksum_sha256: str
    dataset: str
    training_config: dict[str, Any]
    notebook_test_loss_mse: float
    training_history: list[EpochHistoryItem]
    test_benchmark_config: dict[str, Any]
    noise_sweep: list[NoiseSweepPoint]
    unavailable_metrics: list[str]
    limitations: list[str]
