"""Upload payload validation, base64 decoding, rate limiting, and concurrency guards."""

import asyncio
import base64
import binascii
import io
import time
from collections import defaultdict, deque
from threading import Lock

from PIL import Image, UnidentifiedImageError

from app.core.exceptions import (
    InvalidImageError,
    PayloadTooLargeError,
    RateLimitExceededError,
    UnsupportedMediaTypeError,
)

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
JPEG_MAGIC = b"\xff\xd8\xff"
HDF5_MAGIC = b"\x89HDF\r\n\x1a\n"


def _has_forbidden_signature(raw: bytes) -> bool:
    head = raw[:128].lstrip().lower()
    if raw.startswith(HDF5_MAGIC):
        return True
    forbidden_prefixes = (b"<svg", b"<?xml", b"<html", b"<!doctype", b"mz", b"\x7felf", b"pk\x03\x04")
    return any(head.startswith(prefix) for prefix in forbidden_prefixes)


def _detect_magic_format(raw: bytes) -> str | None:
    if raw.startswith(PNG_MAGIC):
        return "PNG"
    if raw.startswith(JPEG_MAGIC):
        return "JPEG"
    return None


def validate_image_bytes(
    raw: bytes,
    *,
    max_bytes: int,
    max_dimension: int,
    allowed_formats: tuple[str, ...] = ("PNG", "JPEG"),
) -> Image.Image:
    """Validate byte limits, magic header, safe Pillow decode, and dimensions."""
    if not raw:
        raise InvalidImageError("Uploaded image payload is empty.")

    if len(raw) > max_bytes:
        raise PayloadTooLargeError(
            f"Image payload ({len(raw)} bytes) exceeds max limit of {max_bytes} bytes.",
            details={"max_bytes": max_bytes},
        )

    if _has_forbidden_signature(raw):
        raise UnsupportedMediaTypeError(
            "Forbidden file type detected. Only PNG and JPEG images are permitted."
        )

    magic_fmt = _detect_magic_format(raw)
    if magic_fmt is None or magic_fmt not in allowed_formats:
        raise UnsupportedMediaTypeError(
            "Unsupported image signature. Only PNG and JPEG images are accepted."
        )

    previous_max_pixels = Image.MAX_IMAGE_PIXELS
    Image.MAX_IMAGE_PIXELS = max_dimension * max_dimension
    try:
        with Image.open(io.BytesIO(raw)) as probe:
            actual_format = (probe.format or "").upper()
            if actual_format not in allowed_formats:
                raise UnsupportedMediaTypeError(
                    f"Unsupported image format '{actual_format}'. Only PNG and JPEG are allowed."
                )
            width, height = probe.size
            if width < 1 or height < 1:
                raise InvalidImageError("Image dimensions must be positive.")
            if width > max_dimension or height > max_dimension:
                raise InvalidImageError(
                    f"Image dimensions ({width}x{height}) exceed max {max_dimension}x{max_dimension}.",
                    details={"max_dimension": max_dimension},
                )
            probe.verify()

        with Image.open(io.BytesIO(raw)) as decoded:
            decoded.load()
            return decoded.copy()
    except (UnsupportedMediaTypeError, InvalidImageError, PayloadTooLargeError):
        raise
    except (Image.DecompressionBombError, UnidentifiedImageError, OSError, ValueError) as exc:
        raise InvalidImageError("Uploaded file is corrupted or cannot be decoded as PNG/JPEG.") from exc
    finally:
        Image.MAX_IMAGE_PIXELS = previous_max_pixels


def decode_base64_image(
    encoded: str,
    *,
    max_bytes: int,
    max_dimension: int,
    allowed_formats: tuple[str, ...] = ("PNG", "JPEG"),
) -> Image.Image:
    """Decode a raw base64 string or data URI into a validated PIL Image."""
    if not encoded or not isinstance(encoded, str):
        raise InvalidImageError("Image base64 payload is empty.")

    payload = encoded.strip()
    if payload.startswith("data:"):
        header, _, b64_part = payload.partition(",")
        if ";base64" not in header.lower() or not b64_part:
            raise InvalidImageError("Malformed data URI image payload.")
        if "svg" in header.lower():
            raise UnsupportedMediaTypeError("SVG images are not permitted.")
        payload = b64_part

    # Quick pre-decode size guardrail (~4/3 expansion)
    if len(payload) > int(max_bytes * 1.45) + 64:
        raise PayloadTooLargeError(
            f"Encoded image payload exceeds max limit of {max_bytes} bytes.",
            details={"max_bytes": max_bytes},
        )

    try:
        raw = base64.b64decode(payload, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise InvalidImageError("Invalid base64 image encoding.") from exc

    return validate_image_bytes(
        raw,
        max_bytes=max_bytes,
        max_dimension=max_dimension,
        allowed_formats=allowed_formats,
    )


class InMemoryRateLimiter:
    """Bounded sliding-window per-client rate limiter."""

    def __init__(self, max_requests: int, window_seconds: float = 60.0, max_tracked_keys: int = 2048) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.max_tracked_keys = max_tracked_keys
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def check(self, key: str) -> None:
        now = time.monotonic()
        cutoff = now - self.window_seconds
        with self._lock:
            if len(self._hits) > self.max_tracked_keys:
                stale_keys = [
                    k for k, dq in self._hits.items()
                    if not dq or dq[-1] <= cutoff
                ]
                for stale in stale_keys:
                    del self._hits[stale]

            bucket = self._hits[key]
            while bucket and bucket[0] <= cutoff:
                bucket.popleft()
            if len(bucket) >= self.max_requests:
                raise RateLimitExceededError()
            bucket.append(now)

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()


class InferenceConcurrencyLimiter:
    """Async semaphore bounding concurrent model executions per worker."""

    def __init__(self, max_concurrent: int) -> None:
        self._semaphore = asyncio.Semaphore(max_concurrent)

    @property
    def semaphore(self) -> asyncio.Semaphore:
        return self._semaphore
