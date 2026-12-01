"""Model prediction post-processing: clipping [0, 1], validation, and PNG encoding."""

import base64
import io

import numpy as np
from PIL import Image

from app.core.exceptions import InferenceExecutionError


def clip_and_validate_prediction(prediction: np.ndarray) -> np.ndarray:
    """Validate prediction shape/finiteness and clip relu outputs strictly to [0.0, 1.0]."""
    arr = np.asarray(prediction, dtype=np.float32)
    if arr.shape != (1, 28, 28, 1):
        raise InferenceExecutionError(
            f"Unexpected model output shape {arr.shape}; expected (1, 28, 28, 1)."
        )
    if not np.isfinite(arr).all():
        raise InferenceExecutionError("Model output contains non-finite values (NaN or Inf).")
    return np.clip(arr, 0.0, 1.0).astype(np.float32)


def tensor_to_pil(tensor: np.ndarray, *, scale: int = 1) -> Image.Image:
    """Convert a (1, 28, 28, 1) or (28, 28) [0, 1] tensor to a grayscale PIL Image."""
    clipped = np.clip(np.asarray(tensor, dtype=np.float32), 0.0, 1.0)
    if clipped.ndim == 4:
        plane = clipped[0, :, :, 0]
    elif clipped.ndim == 3:
        plane = clipped[:, :, 0]
    else:
        plane = clipped

    uint8_img = np.round(plane * 255.0).astype(np.uint8)
    img = Image.fromarray(uint8_img, mode="L")
    if scale > 1:
        img = img.resize((img.width * scale, img.height * scale), resample=Image.Resampling.NEAREST)
    return img


def tensor_to_png_bytes(tensor: np.ndarray, *, scale: int = 1) -> bytes:
    """Encode tensor to PNG bytes preserving native 28x28 resolution when scale=1."""
    img = tensor_to_pil(tensor, scale=scale)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def tensor_to_base64_data_uri(tensor: np.ndarray, *, scale: int = 1) -> str:
    """Encode tensor to a PNG base64 data URI."""
    encoded = base64.b64encode(tensor_to_png_bytes(tensor, scale=scale)).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def pil_to_base64_data_uri(image: Image.Image, *, max_dim: int = 256) -> str:
    """Encode a display-safe preview of an original PIL image as PNG data URI."""
    preview = image.copy()
    if preview.width > max_dim or preview.height > max_dim:
        preview.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
    if preview.mode not in ("L", "RGB", "RGBA"):
        preview = preview.convert("RGB")
    buf = io.BytesIO()
    preview.save(buf, format="PNG")
    encoded = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{encoded}"
