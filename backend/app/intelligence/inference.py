"""Real Keras model inference execution and latency measurement."""

import time
from dataclasses import dataclass

import numpy as np

from app.core.exceptions import InferenceExecutionError, ValidationDomainError
from app.intelligence.model_manager import ModelManager
from app.processing.postprocessing import clip_and_validate_prediction


@dataclass(frozen=True)
class InferenceResult:
    """Output of a single model forward pass."""

    reconstructed_tensor: np.ndarray  # clipped (1, 28, 28, 1) float32 in [0.0, 1.0]
    raw_min: float
    raw_max: float
    inference_ms: float


def execute_inference(manager: ModelManager, input_tensor: np.ndarray) -> InferenceResult:
    """Run synchronous Keras prediction on a validated (1, 28, 28, 1) float32 tensor."""
    if input_tensor.shape != (1, 28, 28, 1) or input_tensor.dtype != np.float32:
        raise ValidationDomainError(
            f"Invalid inference tensor shape/dtype: {input_tensor.shape}, {input_tensor.dtype}."
        )
    if not np.isfinite(input_tensor).all():
        raise ValidationDomainError("Inference input tensor contains non-finite values.")

    model = manager.model
    started = time.perf_counter()
    try:
        raw_output = model.predict(input_tensor, verbose=0)
    except Exception as exc:
        raise InferenceExecutionError(f"Model prediction failed: {type(exc).__name__}") from exc
    elapsed_ms = round((time.perf_counter() - started) * 1000.0, 3)

    raw_arr = np.asarray(raw_output, dtype=np.float32)
    clipped = clip_and_validate_prediction(raw_arr)
    return InferenceResult(
        reconstructed_tensor=clipped,
        raw_min=float(raw_arr.min()),
        raw_max=float(raw_arr.max()),
        inference_ms=elapsed_ms,
    )
