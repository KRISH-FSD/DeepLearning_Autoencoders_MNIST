"""Application service for AI Intelligence Lab layer activation visualization."""

import asyncio

from app.core.config import Settings
from app.core.exceptions import InferenceExecutionError
from app.core.security import InferenceConcurrencyLimiter
from app.intelligence.feature_extractor import extract_layer_activations
from app.intelligence.model_manager import ModelManager
from app.processing.noise_generator import apply_noise
from app.processing.postprocessing import tensor_to_base64_data_uri
from app.processing.preprocessing import preprocess_image
from app.services.sample_service import SampleService


class VisualizationService:
    """Coordinates preprocessing, optional noise, and real layer activation extraction."""

    def __init__(
        self,
        *,
        settings: Settings,
        model_manager: ModelManager,
        sample_service: SampleService,
        concurrency_limiter: InferenceConcurrencyLimiter,
    ) -> None:
        self.settings = settings
        self.model_manager = model_manager
        self.sample_service = sample_service
        self.concurrency_limiter = concurrency_limiter

    async def get_activations(
        self,
        *,
        request_id: str,
        layer_name: str = "max_pooling2d_3",
        max_channels: int = 32,
        file_bytes: bytes | None = None,
        sample_id: str | None = None,
        image_base64: str | None = None,
        noise_enabled: bool = True,
        noise_type: str = "gaussian",
        intensity: float = 0.2,
        seed: int | None = None,
        invert: bool | None = None,
    ) -> dict:
        _ = self.model_manager.model

        resolved = self.sample_service.resolve_input(
            file_bytes=file_bytes,
            sample_id=sample_id,
            image_base64=image_base64,
        )
        pre = preprocess_image(resolved.image, invert=invert)

        if noise_enabled:
            noisy = apply_noise(
                pre.tensor,
                noise_type=noise_type,
                intensity=intensity,
                seed=seed,
            )
            model_input = noisy.corrupted_tensor
        else:
            model_input = pre.tensor

        async with self.concurrency_limiter.semaphore:
            try:
                result = await asyncio.wait_for(
                    asyncio.to_thread(
                        extract_layer_activations,
                        self.model_manager,
                        model_input,
                        layer_name=layer_name,
                        max_channels=max_channels,
                    ),
                    timeout=self.settings.INFERENCE_TIMEOUT_SECONDS,
                )
            except asyncio.TimeoutError as exc:
                raise InferenceExecutionError("Activation extraction timed out.") from exc

        return {
            "request_id": request_id,
            "model_version": self.model_manager.model_version or "unknown",
            "input_preview_base64": tensor_to_base64_data_uri(model_input, scale=1),
            **result,
        }
