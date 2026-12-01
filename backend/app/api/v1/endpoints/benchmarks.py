"""Model benchmarks endpoint exposing verified notebook & test evaluation metrics."""

from fastapi import APIRouter, Request

from app.schemas.benchmarks import BenchmarksResponse
from app.schemas.common import ErrorResponse
from app.services.benchmark_service import BenchmarkService

router = APIRouter(tags=["Benchmarks"])


@router.get(
    "/benchmarks",
    response_model=BenchmarksResponse,
    responses={404: {"model": ErrorResponse}},
    summary="Get Verified Training History and MNIST Test Benchmarks",
)
async def get_benchmarks(request: Request) -> BenchmarksResponse:
    """Return verified training/validation loss curves and reproducible noise-sweep benchmarks."""
    service = BenchmarkService(request.app.state.settings)
    return BenchmarksResponse(**service.get_benchmarks())
