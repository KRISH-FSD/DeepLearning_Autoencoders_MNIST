# Security Audit Report — Reconstruct AI

## 1. Implemented Protections
- **Upload Format & Magic-Byte Validation (`backend/app/core/security.py`):** Accepts strictly PNG (`\x89PNG\r\n\x1a\n`) and JPEG (`\xff\xd8\xff`) payloads verified with `PIL.Image.verify()` and reloaded in memory. Explicitly blocks `<svg`, `<?xml`, `<html`, ELF/PE executables, ZIP archives, and `.h5` HDF5 headers (`415 UNSUPPORTED_MEDIA_TYPE`).
- **Payload & Decompression-Bomb Guardrails:** Enforces `MAX_UPLOAD_BYTES` (`5 MB`, `413 PAYLOAD_TOO_LARGE`) with bounded stream reads (`file.read(max_bytes + 1)`) and caps `Image.MAX_IMAGE_PIXELS` and width/height to `4096×4096`.
- **Rate Limiting & Bounded Concurrency:** Per-client sliding-window `InMemoryRateLimiter` (`RATE_LIMIT_PER_MINUTE=60`, bounded to `2,048` tracked IP buckets with stale eviction) returns `429 RATE_LIMIT_EXCEEDED`. Synchronous Keras inference runs via `asyncio.to_thread` behind `InferenceConcurrencyLimiter` (`MAX_CONCURRENT_INFERENCE=4`) with `INFERENCE_TIMEOUT_SECONDS=10.0`.
- **CORS & HTTP Security Headers:** Production `Settings` rejects wildcard `"*"` in `CORS_ORIGINS` when `APP_ENV=production`. Middleware injects `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, and `Permissions-Policy`. Vercel config mirrors static asset and SPA security headers.
- **Data Privacy & Secret Hygiene:** Uploaded images are processed strictly in memory and never written to disk or logged. Unhandled exceptions return `500 INTERNAL_SERVER_ERROR` with `request_id` and never leak stack traces. `.env` is excluded via `.gitignore`.

## 2. Remaining Risks & Recommendations
- **In-Memory Rate Limiter Scope:** `InMemoryRateLimiter` tracks requests per worker process; multi-worker deployments behind a reverse proxy (Railway/Cloudflare) should rely on platform/edge rate limiting and trusted `X-Forwarded-For` handling if scaling horizontally.
- **Vulnerability Scanning (`pip-audit`):** `pip-audit` was not installed in the offline/local `.venv`; run `pip-audit` and `npm audit` in CI or prior to public release.
- **Trusted Model Artifact:** `models/Auto_digit_encoder.h5` is loaded locally via `compile=False` and checked against SHA-256 `ed683906df42a1d3641cdd2be99b06b20617928532eddced28529389abf1ad95`; never accept user-supplied model artifacts.
