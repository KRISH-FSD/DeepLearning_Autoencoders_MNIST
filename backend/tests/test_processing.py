"""Unit tests for image preprocessing and prediction post-processing."""

import base64

import numpy as np
import pytest
from PIL import Image, ImageDraw

from app.core.exceptions import InferenceExecutionError
from app.processing.postprocessing import (
    clip_and_validate_prediction,
    tensor_to_base64_data_uri,
    tensor_to_png_bytes,
)
from app.processing.preprocessing import preprocess_image


def test_preprocess_rgb_and_rgba_produces_28x28x1_float32():
    rgba = Image.new("RGBA", (100, 80), (0, 0, 0, 0))
    draw = ImageDraw.Draw(rgba)
    draw.rectangle([30, 15, 70, 65], fill=(255, 255, 255, 255))

    result = preprocess_image(rgba)
    assert result.tensor.shape == (1, 28, 28, 1)
    assert result.tensor.dtype == np.float32
    assert float(result.tensor.min()) >= 0.0
    assert float(result.tensor.max()) <= 1.0
    assert result.original_size == (100, 80)
    assert result.polarity_inverted is False


def test_preprocess_auto_inverts_white_background_image():
    light_bg = Image.new("L", (64, 64), color=255)
    draw = ImageDraw.Draw(light_bg)
    draw.line([(32, 10), (32, 54)], fill=0, width=6)

    result = preprocess_image(light_bg, invert=None)
    assert result.polarity_inverted is True
    # Corners should now be dark (near 0) after inversion
    assert float(result.tensor[0, 0, 0, 0]) < 0.1
    # Center stroke should be bright
    assert float(result.tensor[0, 14, 14, 0]) > 0.5


def test_postprocess_clips_relu_overshoot_and_rejects_nan():
    raw = np.full((1, 28, 28, 1), 1.15, dtype=np.float32)
    raw[0, 0, 0, 0] = -0.2
    clipped = clip_and_validate_prediction(raw)
    assert float(clipped.max()) == pytest.approx(1.0)
    assert float(clipped.min()) == pytest.approx(0.0)

    png_bytes = tensor_to_png_bytes(clipped, scale=1)
    assert png_bytes.startswith(b"\x89PNG\r\n\x1a\n")

    uri = tensor_to_base64_data_uri(clipped, scale=4)
    assert uri.startswith("data:image/png;base64,")
    decoded = base64.b64decode(uri.split(",", 1)[1])
    assert decoded.startswith(b"\x89PNG\r\n\x1a\n")

    bad = np.zeros((1, 28, 28, 1), dtype=np.float32)
    bad[0, 0, 0, 0] = np.nan
    with pytest.raises(InferenceExecutionError):
        clip_and_validate_prediction(bad)
