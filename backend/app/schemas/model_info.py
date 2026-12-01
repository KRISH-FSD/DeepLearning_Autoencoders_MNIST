"""Schemas for model metadata inspection."""

from pydantic import BaseModel


class LayerInfoSchema(BaseModel):
    index: int
    name: str
    type: str
    stage: str
    output_shape: list[int]
    params: int
    description: str


class ModelInfoResponse(BaseModel):
    model_name: str
    model_version: str
    checksum_sha256: str
    framework: str
    total_params: int
    trainable_params: int
    input_shape: list[int]
    output_shape: list[int]
    bottleneck_layer: str | None
    bottleneck_shape: list[int] | None
    layers: list[LayerInfoSchema]
