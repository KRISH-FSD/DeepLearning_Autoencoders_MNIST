"""Health check endpoints for liveness and readiness probes."""

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from app.schemas.health import LivenessResponse, ReadinessResponse

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("/live", response_model=LivenessResponse, summary="Liveness Probe")
async def liveness_probe() -> LivenessResponse:
    """Confirm the FastAPI worker process is alive."""
    return LivenessResponse(status="alive")


@router.get(
    "/ready",
    response_model=ReadinessResponse,
    responses={503: {"model": ReadinessResponse}},
    summary="Readiness Probe",
)
async def readiness_probe(request: Request) -> JSONResponse | ReadinessResponse:
    """Report model loading, shape verification, and warmup status."""
    manager = getattr(request.app.state, "model_manager", None)
    if manager is None:
        payload = ReadinessResponse(
            status="not_ready",
            model_loaded=False,
            warmup_completed=False,
            model_name="unknown",
            error="ModelManager is not initialized.",
        )
        return JSONResponse(status_code=503, content=payload.model_dump())

    info = manager.get_readiness_info()
    payload = ReadinessResponse(**info)
    if not manager.is_ready:
        return JSONResponse(status_code=503, content=payload.model_dump())
    return payload
