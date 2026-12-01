"""Unit tests for upload security validation, base64 guards, and rate limiting."""

import base64
import io

import pytest
from PIL import Image

from app.core.exceptions import (
    InvalidImageError,
    PayloadTooLargeError,
    RateLimitExceededError,
    UnsupportedMediaTypeError,
)
from app.core.security import (
    InMemoryRateLimiter,
    decode_base64_image,
    validate_image_bytes,
)


def _make_png_bytes(width: int = 28, height: int = 28, mode: str = "L") -> bytes:
    buf = io.BytesIO()
    img = Image.new(mode, (width, height), color=128)
    img.save(buf, format="PNG")
    return buf.getvalue()


def _make_jpeg_bytes(width: int = 28, height: int = 28) -> bytes:
    buf = io.BytesIO()
    img = Image.new("RGB", (width, height), color=(100, 120, 140))
    img.save(buf, format="JPEG")
    return buf.getvalue()


def test_valid_png_and_jpeg_accepted():
    png_img = validate_image_bytes(_make_png_bytes(), max_bytes=1024 * 1024, max_dimension=4096)
    jpeg_img = validate_image_bytes(_make_jpeg_bytes(), max_bytes=1024 * 1024, max_dimension=4096)
    assert png_img.size == (28, 28)
    assert jpeg_img.size == (28, 28)


def test_empty_and_oversized_payload_rejected():
    with pytest.raises(InvalidImageError):
        validate_image_bytes(b"", max_bytes=1024, max_dimension=512)

    with pytest.raises(PayloadTooLargeError):
        validate_image_bytes(_make_png_bytes(), max_bytes=16, max_dimension=512)


def test_forbidden_svg_and_h5_rejected():
    with pytest.raises(UnsupportedMediaTypeError):
        validate_image_bytes(b'<svg xmlns="http://www.w3.org/2000/svg"></svg>', max_bytes=1024, max_dimension=512)

    with pytest.raises(UnsupportedMediaTypeError):
        validate_image_bytes(b"\x89HDF\r\n\x1a\nfakeh5", max_bytes=1024, max_dimension=512)


def test_corrupted_png_and_oversized_dimensions_rejected():
    corrupted = b"\x89PNG\r\n\x1a\nnot-valid-png-chunks"
    with pytest.raises(InvalidImageError):
        validate_image_bytes(corrupted, max_bytes=1024, max_dimension=512)

    large_png = _make_png_bytes(width=120, height=120)
    with pytest.raises(InvalidImageError):
        validate_image_bytes(large_png, max_bytes=1024 * 1024, max_dimension=64)


def test_decode_base64_image_data_uri():
    raw = _make_png_bytes()
    uri = "data:image/png;base64," + base64.b64encode(raw).decode("ascii")
    img = decode_base64_image(uri, max_bytes=1024 * 1024, max_dimension=512)
    assert img.size == (28, 28)

    with pytest.raises(UnsupportedMediaTypeError):
        decode_base64_image("data:image/svg+xml;base64,PHN2Zz4=", max_bytes=1024, max_dimension=512)


def test_rate_limiter_enforces_limit():
    limiter = InMemoryRateLimiter(max_requests=2, window_seconds=60.0)
    limiter.check("127.0.0.1")
    limiter.check("127.0.0.1")
    with pytest.raises(RateLimitExceededError):
        limiter.check("127.0.0.1")
