"""Colorized pixel-level reconstruction residual error heatmap generator."""

import base64
import io

import numpy as np
from PIL import Image

from app.evaluation.metrics import _to_2d_plane

# Anchor stops for dark-lab scientific error ramp: 0 -> deep navy, mid -> magenta, high -> bright gold
_STOPS = np.array(
    [
        [0.00, 7, 11, 20],
        [0.20, 76, 29, 149],
        [0.50, 219, 39, 119],
        [0.80, 249, 115, 22],
        [1.00, 253, 224, 71],
    ],
    dtype=np.float32,
)


def generate_error_heatmap_base64(
    reference: np.ndarray,
    candidate: np.ndarray,
    *,
    upscale: int = 4,
) -> str:
    """Render |candidate - reference| as an upscaled PNG heatmap data URI."""
    ref = _to_2d_plane(reference)
    cand = _to_2d_plane(candidate)
    err = np.clip(np.abs(cand - ref), 0.0, 1.0)

    r = np.interp(err, _STOPS[:, 0], _STOPS[:, 1])
    g = np.interp(err, _STOPS[:, 0], _STOPS[:, 2])
    b = np.interp(err, _STOPS[:, 0], _STOPS[:, 3])
    rgb = np.stack([r, g, b], axis=-1).round().astype(np.uint8)

    img = Image.fromarray(rgb, mode="RGB")
    if upscale > 1:
        img = img.resize((img.width * upscale, img.height * upscale), resample=Image.Resampling.NEAREST)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")
