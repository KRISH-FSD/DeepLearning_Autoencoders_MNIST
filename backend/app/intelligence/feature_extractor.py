"""Intermediate layer activation and 7x7x8 bottleneck feature map extractor."""

import base64
import io
import time
from threading import Lock
from typing import Any

import keras
import numpy as np
from PIL import Image

from app.core.exceptions import (
    InferenceExecutionError,
    ResourceNotFoundError,
    ValidationDomainError,
)
from app.intelligence.model_manager import ModelManager

MAX_RETURNED_CHANNELS = 32
_EXTRACTOR_CACHE: dict[tuple[str, str], keras.Model] = {}
_CACHE_LOCK = Lock()


def _get_layer_extractor(manager: ModelManager, layer_name: str) -> keras.Model:
    model = manager.model
    layer_names = [layer.name for layer in model.layers]
    if layer_name not in layer_names:
        raise ResourceNotFoundError(
            f"Layer '{layer_name}' does not exist in {manager.model_path.name}.",
            details={"available_layers": layer_names},
        )

    cache_key = (manager.model_version or manager.model_path.name, layer_name)
    with _CACHE_LOCK:
        cached = _EXTRACTOR_CACHE.get(cache_key)
        if cached is not None:
            return cached
        target_layer = model.get_layer(layer_name)
        extractor = keras.Model(inputs=model.inputs, outputs=target_layer.output)
        _EXTRACTOR_CACHE[cache_key] = extractor
        return extractor


def _channel_to_base64_png(channel_2d: np.ndarray, *, upscale: int = 4) -> str:
    arr = np.asarray(channel_2d, dtype=np.float32)
    c_min = float(arr.min())
    c_max = float(arr.max())
    if c_max - c_min > 1e-8:
        norm = (arr - c_min) / (c_max - c_min)
    else:
        norm = np.zeros_like(arr, dtype=np.float32)

    uint8_map = np.round(np.clip(norm, 0.0, 1.0) * 255.0).astype(np.uint8)
    img = Image.fromarray(uint8_map, mode="L")
    if upscale > 1:
        img = img.resize((img.width * upscale, img.height * upscale), resample=Image.Resampling.NEAREST)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def extract_layer_activations(
    manager: ModelManager,
    input_tensor: np.ndarray,
    *,
    layer_name: str = "max_pooling2d_3",
    max_channels: int = MAX_RETURNED_CHANNELS,
) -> dict[str, Any]:
    """Run real forward pass up to target layer and return bounded activation thumbnails."""
    if input_tensor.shape != (1, 28, 28, 1) or input_tensor.dtype != np.float32:
        raise ValidationDomainError(
            f"Invalid activation input tensor shape/dtype: {input_tensor.shape}, {input_tensor.dtype}."
        )
    if max_channels < 1 or max_channels > MAX_RETURNED_CHANNELS:
        raise ValidationDomainError(f"max_channels must be between 1 and {MAX_RETURNED_CHANNELS}.")

    extractor = _get_layer_extractor(manager, layer_name)
    meta = manager.get_metadata()
    layer_meta = next((item for item in meta["layers"] if item["name"] == layer_name), None)

    started = time.perf_counter()
    try:
        activations = np.asarray(extractor.predict(input_tensor, verbose=0), dtype=np.float32)
    except Exception as exc:
        raise InferenceExecutionError(f"Activation extraction failed: {type(exc).__name__}") from exc
    elapsed_ms = round((time.perf_counter() - started) * 1000.0, 3)

    if activations.ndim != 4 or activations.shape[0] != 1 or not np.isfinite(activations).all():
        raise InferenceExecutionError("Layer activation output shape or values are invalid.")

    _, height, width, total_channels = activations.shape
    limit = min(int(total_channels), int(max_channels))
    channels: list[dict[str, Any]] = []

    for idx in range(limit):
        plane = activations[0, :, :, idx]
        sparsity = float(np.mean(plane <= 1e-6))
        channels.append(
            {
                "index": idx,
                "min": round(float(plane.min()), 5),
                "max": round(float(plane.max()), 5),
                "mean": round(float(plane.mean()), 5),
                "sparsity": round(sparsity, 4),
                "map_base64": _channel_to_base64_png(plane, upscale=4 if height <= 14 else 2),
            }
        )

    return {
        "layer_name": layer_name,
        "layer_type": layer_meta["type"] if layer_meta else "Unknown",
        "stage": layer_meta["stage"] if layer_meta else "unknown",
        "output_shape": [int(height), int(width), int(total_channels)],
        "channel_count": int(total_channels),
        "returned_channels": limit,
        "truncated": int(total_channels) > limit,
        "extraction_ms": elapsed_ms,
        "channels": channels,
    }
