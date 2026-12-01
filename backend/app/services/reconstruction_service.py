"""Application service coordinating the end-to-end AI reconstruction workflow."""

import asyncio
import time

from app.core.config import Settings
from app.core.exceptions import InferenceExecutionError
from app.core.security import InferenceConcurrencyLimiter
from app.evaluation.heatmap import generate_error_heatmap_base64
from app.evaluation.metrics import evaluate_reconstruction
from app.intelligence.inference import execute_inference
from app.intelligence.model_manager import ModelManager
from app.processing.noise_generator import apply_noise
from app.processing.postprocessing import (
    pil_to_base64_data_uri,
    tensor_to_base64_data_uri,
)
from app.processing.preprocessing import preprocess_image
from app.services.sample_service import SampleService

_BASE_WARNINGS = [
    "Trained exclusively on centered 28x28 white-on-black handwritten MNIST digits.",
    "Not suitable for general photography, color scenes, or high-resolution restoration.",
]


class ReconstructionService:
    """Orchestrates validation, preprocessing, optional noise, inference, and evaluation."""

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

    async def reconstruct(
        self,
        *,
        request_id: str,
        file_bytes: bytes | None = None,
        sample_id: str | None = None,
        image_base64: str | None = None,
        noise_enabled: bool = True,
        noise_type: str = "gaussian",
        intensity: float = 0.2,
        seed: int | None = None,
        invert: bool | None = None,
        has_clean_reference: bool | None = None,
    ) -> dict:
        started_total = time.perf_counter()
        _ = self.model_manager.model

        resolved = self.sample_service.resolve_input(
            file_bytes=file_bytes,
            sample_id=sample_id,
            image_base64=image_base64,
        )
        pre = preprocess_image(resolved.image, invert=invert)

        if noise_enabled:
            noise_res = apply_noise(
                pre.tensor,
                noise_type=noise_type,
                intensity=intensity,
                seed=seed,
            )
            inference_input = noise_res.corrupted_tensor
            noise_params = {
                "enabled": True,
                "noise_type": noise_res.noise_type,
                "intensity": noise_res.intensity,
                "seed": noise_res.seed,
                "experimental_mode": noise_res.experimental_mode,
            }
        else:
            inference_input = pre.tensor
            noise_params = {
                "enabled": False,
                "noise_type": "none",
                "intensity": 0.0,
                "seed": seed,
                "experimental_mode": False,
            }

        async with self.concurrency_limiter.semaphore:
            try:
                inference_res = await asyncio.wait_for(
                    asyncio.to_thread(execute_inference, self.model_manager, inference_input),
                    timeout=self.settings.INFERENCE_TIMEOUT_SECONDS,
                )
            except asyncio.TimeoutError as exc:
                raise InferenceExecutionError("Model inference timed out.") from exc

        if has_clean_reference is not None:
            clean_ref_available = bool(has_clean_reference)
        else:
            clean_ref_available = resolved.is_curated_clean_sample or noise_enabled

        clean_ref_tensor = pre.tensor if clean_ref_available else None
        evaluation = evaluate_reconstruction(
            clean_reference=clean_ref_tensor,
            noisy_input=inference_input,
            reconstructed=inference_res.reconstructed_tensor,
        )
        heatmap_ref = clean_ref_tensor if clean_ref_tensor is not None else inference_input
        heatmap_target = "reconstructed_vs_clean" if clean_ref_available else "input_vs_output_delta"
        error_heatmap_b64 = generate_error_heatmap_base64(
            heatmap_ref, inference_res.reconstructed_tensor
        )

        total_ms = round((time.perf_counter() - started_total) * 1000.0, 3)

        if clean_ref_available:
            reference_notice = (
                "Clean ground-truth reference is available; MSE, MAE, PSNR, and SSIM reflect "
                "actual restoration quality against the clean target."
            )
        else:
            reference_notice = (
                "No clean ground-truth reference image is available for this upload; "
                "restoration quality cannot be objectively measured against ground truth. "
                "Input-to-output delta is shown separately."
            )

        warnings = list(_BASE_WARNINGS)
        if noise_params["experimental_mode"]:
            warnings.append(
                f"Noise mode '{noise_params['noise_type']}' is an experimental stress test; "
                "the model was trained only on Gaussian noise."
            )

        return {
            "request_id": request_id,
            "model_version": self.model_manager.model_version or "unknown",
            "input_shape": [28, 28, 1],
            "output_shape": [28, 28, 1],
            "polarity_inverted": pre.polarity_inverted,
            "original_preview_base64": pil_to_base64_data_uri(resolved.image, max_dim=160),
            "preprocessed_base64": tensor_to_base64_data_uri(pre.tensor, scale=1),
            "corrupted_base64": tensor_to_base64_data_uri(inference_input, scale=1),
            "reconstructed_base64": tensor_to_base64_data_uri(inference_res.reconstructed_tensor, scale=1),
            "error_heatmap_base64": error_heatmap_b64,
            "heatmap_target": heatmap_target,
            "noise_params": noise_params,
            "timing": {
                "inference_ms": inference_res.inference_ms,
                "total_ms": total_ms,
            },
            "has_clean_reference": clean_ref_available,
            "reference_notice": reference_notice,
            "evaluation_metrics": evaluation,
            "warnings_and_limitations": warnings,
        }
