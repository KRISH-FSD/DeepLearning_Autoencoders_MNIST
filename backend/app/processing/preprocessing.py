"""Pure image preprocessing pipeline matching Autoencoders.ipynb (28x28x1 float32 [0,1])."""

from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageOps

from app.core.exceptions import ValidationDomainError

TARGET_SIZE = (28, 28)


@dataclass(frozen=True)
class PreprocessResult:
    """Output of deterministic image preprocessing."""

    tensor: np.ndarray  # shape (1, 28, 28, 1), dtype float32, range [0.0, 1.0]
    original_size: tuple[int, int]
    polarity_inverted: bool


def _flatten_to_grayscale(image: Image.Image) -> Image.Image:
    """Convert any RGB/RGBA/LA/P/L image cleanly onto a black background grayscale."""
    if image.mode in ("RGBA", "LA") or (image.mode == "P" and "transparency" in image.info):
        rgba = image.convert("RGBA")
        background = Image.new("RGBA", rgba.size, (0, 0, 0, 255))
        composited = Image.alpha_composite(background, rgba)
        return composited.convert("L")
    return image.convert("L")


def _should_invert_polarity(gray_array_0_1: np.ndarray) -> bool:
    """Detect light-background/dark-ink images using border & overall luminance."""
    h, w = gray_array_0_1.shape
    if h >= 4 and w >= 4:
        border = np.concatenate(
            [
                gray_array_0_1[0, :],
                gray_array_0_1[-1, :],
                gray_array_0_1[:, 0],
                gray_array_0_1[:, -1],
            ]
        )
        return float(border.mean()) > 0.55 and float(gray_array_0_1.mean()) > 0.45
    return float(gray_array_0_1.mean()) > 0.55


def _resize_and_center(gray: Image.Image, center_digit: bool = True) -> Image.Image:
    """Resize preserving aspect ratio and optionally center foreground mass in 28x28."""
    if gray.size == TARGET_SIZE:
        return gray

    arr = np.asarray(gray, dtype=np.float32) / 255.0
    if center_digit:
        mask = arr > 0.15
        if mask.any():
            ys, xs = np.where(mask)
            y0, y1 = int(ys.min()), int(ys.max()) + 1
            x0, x1 = int(xs.min()), int(xs.max()) + 1
            cropped = gray.crop((x0, y0, x1, y1))
            inner = ImageOps.contain(cropped, (20, 20), method=Image.Resampling.LANCZOS)
            canvas = Image.new("L", TARGET_SIZE, color=0)
            offset_x = (TARGET_SIZE[0] - inner.width) // 2
            offset_y = (TARGET_SIZE[1] - inner.height) // 2
            canvas.paste(inner, (offset_x, offset_y))
            return canvas

    return ImageOps.pad(gray, TARGET_SIZE, method=Image.Resampling.LANCZOS, color=0)


def preprocess_image(
    image: Image.Image,
    *,
    invert: bool | None = None,
    center_digit: bool = True,
) -> PreprocessResult:
    """Convert a validated PIL Image into a (1, 28, 28, 1) float32 tensor in [0.0, 1.0]."""
    if image.width < 1 or image.height < 1:
        raise ValidationDomainError("Image dimensions must be positive.")

    original_size = (image.width, image.height)
    gray = _flatten_to_grayscale(image)
    raw_arr = np.asarray(gray, dtype=np.float32) / 255.0

    should_invert = _should_invert_polarity(raw_arr) if invert is None else bool(invert)
    if should_invert:
        gray = ImageOps.invert(gray)

    sized = _resize_and_center(gray, center_digit=center_digit)
    normalized = np.clip(np.asarray(sized, dtype=np.float32) / 255.0, 0.0, 1.0)
    tensor = normalized.reshape((1, 28, 28, 1)).astype(np.float32)

    return PreprocessResult(
        tensor=tensor,
        original_size=original_size,
        polarity_inverted=should_invert,
    )
