"""Health probe schemas."""

from pydantic import BaseModel


class LivenessResponse(BaseModel):
    status: str


class ReadinessResponse(BaseModel):
    status: str
    model_loaded: bool
    warmup_completed: bool
    model_name: str
    model_version: str | None = None
    checksum_sha256: str | None = None
    input_shape: list[int] | None = None
    output_shape: list[int] | None = None
    error: str | None = None
