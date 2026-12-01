"""Typed domain exceptions for Reconstruct AI."""

from typing import Any


class AppError(Exception):
    """Base domain exception mapped to a standardized HTTP JSON envelope."""

    def __init__(
        self,
        message: str,
        *,
        code: str = "APP_ERROR",
        status_code: int = 400,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details or {}


class InvalidImageError(AppError):
    def __init__(self, message: str = "Uploaded file is not a valid image.", details: dict[str, Any] | None = None) -> None:
        super().__init__(message, code="INVALID_IMAGE", status_code=400, details=details)


class UnsupportedMediaTypeError(AppError):
    def __init__(
        self,
        message: str = "Unsupported file format. Only PNG and JPEG images are accepted.",
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, code="UNSUPPORTED_MEDIA_TYPE", status_code=415, details=details)


class PayloadTooLargeError(AppError):
    def __init__(
        self,
        message: str = "Uploaded payload exceeds the maximum allowed size.",
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, code="PAYLOAD_TOO_LARGE", status_code=413, details=details)


class ValidationDomainError(AppError):
    def __init__(self, message: str, details: dict[str, Any] | None = None) -> None:
        super().__init__(message, code="VALIDATION_ERROR", status_code=422, details=details)


class ResourceNotFoundError(AppError):
    def __init__(self, message: str, details: dict[str, Any] | None = None) -> None:
        super().__init__(message, code="NOT_FOUND", status_code=404, details=details)


class RateLimitExceededError(AppError):
    def __init__(self, message: str = "Rate limit exceeded. Please retry shortly.") -> None:
        super().__init__(message, code="RATE_LIMIT_EXCEEDED", status_code=429)


class ModelNotReadyError(AppError):
    def __init__(self, message: str = "AI model is not loaded or failed readiness check.") -> None:
        super().__init__(message, code="MODEL_NOT_READY", status_code=503)


class InferenceExecutionError(AppError):
    def __init__(self, message: str = "Model inference failed.", details: dict[str, Any] | None = None) -> None:
        super().__init__(message, code="INFERENCE_FAILED", status_code=500, details=details)
