"""Application service for reproducible noise simulation."""

from app.processing.noise_generator import apply_noise
from app.processing.postprocessing import (
    pil_to_base64_data_uri,
    tensor_to_base64_data_uri,
)
from app.processing.preprocessing import preprocess_image
from app.services.sample_service import SampleService


class NoiseService:
    """Applies reproducible noise to a validated input image for studio preview."""

    def __init__(self, sample_service: SampleService) -> None:
        self.sample_service = sample_service

    def simulate(
        self,
        *,
        request_id: str,
        file_bytes: bytes | None = None,
        sample_id: str | None = None,
        image_base64: str | None = None,
        noise_type: str = "gaussian",
        intensity: float = 0.2,
        seed: int | None = None,
        invert: bool | None = None,
    ) -> dict:
        resolved = self.sample_service.resolve_input(
            file_bytes=file_bytes,
            sample_id=sample_id,
            image_base64=image_base64,
        )
        pre = preprocess_image(resolved.image, invert=invert)
        noisy = apply_noise(
            pre.tensor,
            noise_type=noise_type,
            intensity=intensity,
            seed=seed,
        )

        return {
            "request_id": request_id,
            "original_preview_base64": pil_to_base64_data_uri(resolved.image, max_dim=160),
            "preprocessed_base64": tensor_to_base64_data_uri(pre.tensor, scale=1),
            "corrupted_base64": tensor_to_base64_data_uri(noisy.corrupted_tensor, scale=1),
            "polarity_inverted": pre.polarity_inverted,
            "noise_type": noisy.noise_type,
            "intensity": noisy.intensity,
            "seed": noisy.seed,
            "experimental_mode": noisy.experimental_mode,
        }
