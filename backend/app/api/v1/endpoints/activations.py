"""Layer activation extraction endpoint for the AI Intelligence Lab."""

from typing import Annotated

from fastapi import APIRouter, File, Form, Request, UploadFile

from app.schemas.activations import ActivationsResponse
from app.schemas.common import ErrorResponse
from app.services.sample_service import SampleService
from app.services.visualization_service import VisualizationService

router = APIRouter(tags=["Intelligence Lab"])


@router.post(
    "/activations",
    response_model=ActivationsResponse,
    responses={
        400: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        413: {"model": ErrorResponse},
        415: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
    },
    summary="Extract Real Intermediate Feature Maps for Selected Layer",
)
async def extract_activations(
    request: Request,
    file: Annotated[UploadFile | None, File()] = None,
    sample_id: Annotated[str | None, Form()] = None,
    image_base64: Annotated[str | None, Form()] = None,
    layer_name: Annotated[str, Form()] = "max_pooling2d_3",
    max_channels: Annotated[int, Form()] = 32,
    noise_enabled: Annotated[bool, Form()] = True,
    noise_type: Annotated[str, Form()] = "gaussian",
    intensity: Annotated[float, Form()] = 0.2,
    seed: Annotated[int | None, Form()] = None,
    invert: Annotated[bool | None, Form()] = None,
) -> ActivationsResponse:
    """Return bounded PNG activation maps for a verified layer on the active input."""
    settings = request.app.state.settings
    file_bytes: bytes | None = None
    if file is not None:
        file_bytes = await file.read(settings.MAX_UPLOAD_BYTES + 1)

    sample_service = SampleService(settings)
    service = VisualizationService(
        settings=settings,
        model_manager=request.app.state.model_manager,
        sample_service=sample_service,
        concurrency_limiter=request.app.state.concurrency_limiter,
    )
    result = await service.get_activations(
        request_id=getattr(request.state, "request_id", "-"),
        layer_name=layer_name,
        max_channels=max_channels,
        file_bytes=file_bytes,
        sample_id=sample_id,
        image_base64=image_base64,
        noise_enabled=noise_enabled,
        noise_type=noise_type,
        intensity=intensity,
        seed=seed,
        invert=invert,
    )
    return ActivationsResponse(**result)
