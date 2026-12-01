# Performance & Resource Report — Reconstruct AI

## 1. Backend Measurements (Measured on Local CPU Runtime)
Measured via `psutil` + FastAPI `TestClient` against `models/Auto_digit_encoder.h5` (Python 3.10.11, TensorFlow 2.21.0, 10 sequential `/reconstruct` + `/activations` requests):

| Metric | Measured Result | Notes |
|---|---|---|
| TensorFlow/App Import Time | `7,383.8 ms` (~7.38 s) | One-time per worker startup |
| Cold Startup + Model Warmup | `7,783.9 ms` (~7.78 s) | Includes `load_model` + `(1,28,28,1)` warmup |
| Process RSS Before Model Load | `45.8 MB` | Base Python process |
| Process RSS After Model Load | `379.5 MB` | Loaded TensorFlow + `Auto_digit_encoder.h5` |
| Process RSS After 20 API Calls | `385.0 MB` | +5.5 MB delta; stable memory profile |
| Warm Model Inference Mean | `86.06 ms` | Single-image Keras forward pass on CPU |
| Warm Model Inference P95 | `98.26 ms` | Within `< 150 ms` CPU target |
| `/api/v1/reconstruct` Mean | `96.67 ms` | End-to-end preprocessing, noise, inference, metrics, heatmap, PNG |
| `/api/v1/activations` Mean | `90.44 ms` | Bottleneck `max_pooling2d_3` (8 channels) extraction & PNG encode |

## 2. Frontend Bundle Optimization
- Implemented `React.lazy()` + `<Suspense>` inside `StudioLayout` for `/studio`, `/intelligence-lab`, `/benchmarks`, `/gallery`, and `/about`.
- Configured `manualChunks` in `frontend/vite.config.js` (`vendor-react`, `vendor-charts`, `vendor-motion`), reducing the initial main script from `812.14 kB` down to **`36.70 kB`** (`12.69 kB` gzip) and keeping every chunk under Vite's `500 kB` threshold:
  - `index`: `36.70 kB` (`12.69 kB` gzip)
  - `StudioPage`: `42.62 kB` (`14.32 kB` gzip)
  - `IntelligenceLabPage`: `11.97 kB` (`3.87 kB` gzip)
  - `BenchmarksPage`: `6.63 kB` (`2.18 kB` gzip)
  - `vendor-react`: `244.42 kB` (`77.96 kB` gzip)
  - `vendor-charts`: `463.58 kB` (`130.32 kB` gzip — loaded only on `/studio` & `/benchmarks`)

## 3. Concurrency & Payload Protections
- Synchronous Keras inference is offloaded via `asyncio.to_thread` under `InferenceConcurrencyLimiter` (`MAX_CONCURRENT_INFERENCE=4`), keeping `/api/v1/health/live` non-blocking.
- `/api/v1/activations` bounds output to at most `32` channels encoded as compact grayscale PNG thumbnails (`scale=2` or `4`).
- Frontend debounces live `/api/v1/noise` requests (`180 ms`) and cancels stale in-flight fetches via `AbortController`.
