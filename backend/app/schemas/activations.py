"""Schemas for intermediate layer activation extraction."""

from pydantic import BaseModel


class ActivationChannelSchema(BaseModel):
    index: int
    min: float
    max: float
    mean: float
    sparsity: float
    map_base64: str


class ActivationsResponse(BaseModel):
    request_id: str
    model_version: str
    input_preview_base64: str
    layer_name: str
    layer_type: str
    stage: str
    output_shape: list[int]
    channel_count: int
    returned_channels: int
    truncated: bool
    extraction_ms: float
    channels: list[ActivationChannelSchema]
