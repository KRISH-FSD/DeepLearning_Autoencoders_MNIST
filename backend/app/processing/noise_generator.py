"""Reproducible noise and degradation simulation aligned with training pipeline."""

from dataclasses import dataclass
from typing import Literal

import numpy as np
from PIL import Image, ImageFilter

from app.core.exceptions import ValidationDomainError

NoiseType = Literal["none", "gaussian", "salt_pepper", "blur", "occlusion"]
SUPPORTED_NOISE_TYPES = ("none", "gaussian", "salt_pepper", "blur", "occlusion")
EXPERIMENTAL_NOISE_TYPES = ("salt_pepper", "blur", "occlusion")


@dataclass(frozen=True)
class NoiseResult:
    """Output of deterministic noise simulation."""

    corrupted_tensor: np.ndarray  # shape (1, 28, 28, 1), float32 in [0.0, 1.0]
    noise_type: str
    intensity: float
    seed: int
    experimental_mode: bool


def apply_noise(
    clean_tensor: np.ndarray,
    *,
    noise_type: str = "gaussian",
    intensity: float = 0.2,
    seed: int | None = None,
) -> NoiseResult:
    """Apply reproducible noise/corruption to a (1, 28, 28, 1) tensor in [0.0, 1.0]."""
    if clean_tensor.shape != (1, 28, 28, 1):
        raise ValidationDomainError(
            f"Expected tensor shape (1, 28, 28, 1), received {clean_tensor.shape}."
        )
    if noise_type not in SUPPORTED_NOISE_TYPES:
        raise ValidationDomainError(
            f"Unsupported noise_type '{noise_type}'. Allowed: {', '.join(SUPPORTED_NOISE_TYPES)}."
        )
    if not (0.0 <= intensity <= 1.0) or not np.isfinite(intensity):
        raise ValidationDomainError("Noise intensity must be a finite number between 0.0 and 1.0.")

    resolved_seed = int(seed) if seed is not None else int(np.random.SeedSequence().generate_state(1)[0] % 2_147_483_647)
    rng = np.random.default_rng(resolved_seed)
    base = np.clip(clean_tensor.astype(np.float32), 0.0, 1.0)

    if noise_type == "none" or intensity == 0.0:
        corrupted = base.copy()
    elif noise_type == "gaussian":
        # Matches Autoencoders.ipynb: x_noisy = np.clip(x + factor * N(0, 1), 0.0, 1.0)
        noise = rng.normal(loc=0.0, scale=1.0, size=base.shape).astype(np.float32)
        corrupted = np.clip(base + np.float32(intensity) * noise, 0.0, 1.0)
    elif noise_type == "salt_pepper":
        corrupted = base.copy()
        prob = intensity * 0.5
        rand_map = rng.random(base.shape, dtype=np.float32)
        corrupted[rand_map < (prob * 0.5)] = 1.0
        corrupted[(rand_map >= (prob * 0.5)) & (rand_map < prob)] = 0.0
    elif noise_type == "blur":
        radius = max(0.1, float(intensity) * 2.5)
        img_2d = (base[0, :, :, 0] * 255.0).round().astype(np.uint8)
        blurred = Image.fromarray(img_2d, mode="L").filter(ImageFilter.GaussianBlur(radius=radius))
        corrupted = (np.asarray(blurred, dtype=np.float32) / 255.0).reshape((1, 28, 28, 1))
    else:  # occlusion (experimental cutout mask)
        corrupted = base.copy()
        box = max(2, round(4 + intensity * 12))
        top = int(rng.integers(0, max(1, 28 - box + 1)))
        left = int(rng.integers(0, max(1, 28 - box + 1)))
        corrupted[:, top : top + box, left : left + box, :] = 0.0

    corrupted = np.clip(corrupted.astype(np.float32), 0.0, 1.0)
    return NoiseResult(
        corrupted_tensor=corrupted,
        noise_type=noise_type,
        intensity=float(intensity),
        seed=resolved_seed,
        experimental_mode=noise_type in EXPERIMENTAL_NOISE_TYPES,
    )
