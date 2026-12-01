"""Image reconstruction endpoint."""

from typing import Annotated

from fastapi import APIRouter, File, Form, Request, UploadFile

from app.schemas.common import ErrorResponse
from app.schemas.reconstruction import ReconstructionResponse
from app.services.reconstruction_service import ReconstructionService
from app.services.sample_service import SampleService

router = APIRouter(tags=["Reconstruction"])


@router.post(
    "/reconstruct",
    response_model=ReconstructionResponse,
    responses={
        400: {"model": ErrorResponse},
        413: {"model": ErrorResponse},
        415: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
    },
    summary="Reconstruct Corrupted or Handwritten Digit Image",
)
async def reconstruct_image(
    request: Request,
    file: Annotated[UploadFile | None, File()] = None,
    sample_id: Annotated[str | None, Form()] = None,
    image_base64: Annotated[str | None, Form()] = None,
    noise_enabled: Annotated[bool, Form()] = True,
    noise_type: Annotated[str, Form()] = "gaussian",
    intensity: Annotated[float, Form()] = 0.2,
    seed: Annotated[int | None, Form()] = None,
    invert: Annotated[bool | None, Form()] = None,
    has_clean_reference: Annotated[bool | None, Form()] = None,
) -> ReconstructionResponse:
    """Run validated preprocessing, optional noise, and real autoencoder inference."""
    settings = request.app.state.settings
    file_bytes: bytes | None = None
    if file is not None:
        file_bytes = await file.read(settings.MAX_UPLOAD_BYTES + 1)

    sample_service = SampleService(settings)
    service = ReconstructionService(
        settings=settings,
        model_manager=request.app.state.model_manager,
        sample_service=sample_service,
        concurrency_limiter=request.app.state.concurrency_limiter,
    )
    result = await service.reconstruct(
        request_id=getattr(request.state, "request_id", "-"),
        file_bytes=file_bytes,
        sample_id=sample_id,
        image_base64=image_base64,
        noise_enabled=noise_enabled,
        noise_type=noise_type,
        intensity=intensity,
        seed=seed,
        invert=invert,
        has_clean_reference=has_clean_reference,
    )
    return ReconstructionResponse(**result)
