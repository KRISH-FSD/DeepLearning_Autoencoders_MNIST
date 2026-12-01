"""Schemas for noise simulation and image reconstruction endpoints."""

from pydantic import BaseModel, Field


class NoiseParamsSchema(BaseModel):
    enabled: bool
    noise_type: str
    intensity: float = Field(ge=0.0, le=1.0)
    seed: int | None = None
    experimental_mode: bool = False


class NoiseResponse(BaseModel):
    request_id: str
    original_preview_base64: str
    preprocessed_base64: str
    corrupted_base64: str
    polarity_inverted: bool
    noise_type: str
    intensity: float
    seed: int
    experimental_mode: bool


class TimingSchema(BaseModel):
    inference_ms: float
    total_ms: float


class MetricPairSchema(BaseModel):
    mse: float
    mae: float
    psnr: float
    ssim: float
    exact_match: bool


class ImprovementMetricsSchema(BaseModel):
    mse_delta: float
    mse_reduction_pct: float
    psnr_gain_db: float
    ssim_gain: float


class HistogramBinSchema(BaseModel):
    range: str
    count: int


class EvaluationMetricsSchema(BaseModel):
    has_clean_reference: bool
    noisy_vs_clean: MetricPairSchema | None = None
    reconstructed_vs_clean: MetricPairSchema | None = None
    improvement: ImprovementMetricsSchema | None = None
    input_vs_output_delta: MetricPairSchema
    histogram_target: str
    error_histogram: list[HistogramBinSchema]


class ReconstructionResponse(BaseModel):
    request_id: str
    model_version: str
    input_shape: list[int]
    output_shape: list[int]
    polarity_inverted: bool
    original_preview_base64: str
    preprocessed_base64: str
    corrupted_base64: str
    reconstructed_base64: str
    error_heatmap_base64: str
    heatmap_target: str
    noise_params: NoiseParamsSchema
    timing: TimingSchema
    has_clean_reference: bool
    reference_notice: str
    evaluation_metrics: EvaluationMetricsSchema
    warnings_and_limitations: list[str]
