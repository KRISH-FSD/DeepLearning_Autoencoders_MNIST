"""Model metadata endpoint."""

from fastapi import APIRouter, Request

from app.schemas.common import ErrorResponse
from app.schemas.model_info import ModelInfoResponse
from app.services.model_info_service import ModelInfoService

router = APIRouter(tags=["Model"])


@router.get(
    "/model-info",
    response_model=ModelInfoResponse,
    responses={503: {"model": ErrorResponse}},
    summary="Get Verified Model Architecture & Metadata",
)
async def get_model_info(request: Request) -> ModelInfoResponse:
    """Return layer topology, shapes, parameter counts, and checksum from the loaded H5 model."""
    service = ModelInfoService(request.app.state.model_manager)
    return ModelInfoResponse(**service.get_model_info())
