"""Curated MNIST sample gallery endpoint."""

from fastapi import APIRouter, Request

from app.schemas.samples import SampleListResponse
from app.services.sample_service import SampleService

router = APIRouter(tags=["Samples"])


@router.get(
    "/samples",
    response_model=SampleListResponse,
    summary="List Curated MNIST Test Samples",
)
async def list_samples(request: Request) -> SampleListResponse:
    """Return curated handwritten digit samples from data/samples/."""
    service = SampleService(request.app.state.settings)
    return SampleListResponse(samples=service.list_samples())
