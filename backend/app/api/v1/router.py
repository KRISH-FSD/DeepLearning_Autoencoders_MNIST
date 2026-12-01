"""API v1 router aggregator."""

from fastapi import APIRouter

from app.api.v1.endpoints import (
    activations,
    benchmarks,
    health,
    model_info,
    noise,
    reconstruct,
    samples,
)

api_v1_router = APIRouter()
api_v1_router.include_router(health.router)
api_v1_router.include_router(model_info.router)
api_v1_router.include_router(samples.router)
api_v1_router.include_router(benchmarks.router)
api_v1_router.include_router(noise.router)
api_v1_router.include_router(reconstruct.router)
api_v1_router.include_router(activations.router)
