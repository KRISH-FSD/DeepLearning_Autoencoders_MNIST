"""Noise simulation endpoint."""

from typing import Annotated

from fastapi import APIRouter, File, Form, Request, UploadFile

from app.schemas.common import ErrorResponse
from app.schemas.reconstruction import NoiseResponse
from app.services.noise_service import NoiseService
from app.services.sample_service import SampleService

router = APIRouter(tags=["Noise Simulation"])


@router.post(
    "/noise",
    response_model=NoiseResponse,
    responses={
        400: {"model": ErrorResponse},
        413: {"model": ErrorResponse},
        415: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
    },
    summary="Simulate Reproducible Noise on Input Digit",
)
async def simulate_noise(
    request: Request,
    file: Annotated[UploadFile | None, File()] = None,
    sample_id: Annotated[str | None, Form()] = None,
    image_base64: Annotated[str | None, Form()] = None,
    noise_type: Annotated[str, Form()] = "gaussian",
    intensity: Annotated[float, Form()] = 0.2,
    seed: Annotated[int | None, Form()] = None,
    invert: Annotated[bool | None, Form()] = None,
) -> NoiseResponse:
    """Apply deterministic noise to an uploaded, base64, or sample digit image."""
    settings = request.app.state.settings
    file_bytes: bytes | None = None
    if file is not None:
        file_bytes = await file.read(settings.MAX_UPLOAD_BYTES + 1)

    sample_service = SampleService(settings)
    service = NoiseService(sample_service)
    result = service.simulate(
        request_id=getattr(request.state, "request_id", "-"),
        file_bytes=file_bytes,
        sample_id=sample_id,
        image_base64=image_base64,
        noise_type=noise_type,
        intensity=intensity,
        seed=seed,
        invert=invert,
    )
    return NoiseResponse(**result)
