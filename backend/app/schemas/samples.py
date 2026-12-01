"""Schemas for curated MNIST sample gallery."""

from pydantic import BaseModel


class SampleItemSchema(BaseModel):
    id: str
    label: str
    source: str
    test_index: int
    preview_base64: str


class SampleListResponse(BaseModel):
    samples: list[SampleItemSchema]
