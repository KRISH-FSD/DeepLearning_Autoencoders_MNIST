# Architecture Overview — Reconstruct AI

## System Pattern

**Layered Architecture + Modular Monolith** with strict unidirectional dependencies across 8 logical layers.

```
1. Presentation Layer        (frontend/src/pages, layouts, features, components)
         |
         v  HTTP (/api/v1) via centralized frontend/src/services/
2. API & Communication Layer (backend/app/api/v1/endpoints, schemas, middleware)
3. Security & Validation     (backend/app/core/security.py, rate & concurrency limits)
4. Application & Service     (backend/app/services/)
5. Image Processing Layer    (backend/app/processing/)
6. AI Inference Layer        (backend/app/intelligence/)
7. Post-processing & Eval    (backend/app/processing/postprocessing.py, evaluation/)
8. Data & Storage Layer      (backend/app/repositories/, data/samples/, data/benchmarks/)
```

## Backend Services & Modules (`backend/app/`)

- `core/`: Centralized `Pydantic Settings` (`config.py`), upload byte/dimension/magic-byte validation (`security.py`), typed domain exceptions (`exceptions.py`), structured request/inference logging (`logging.py`).
- `processing/`:
  - `preprocessing.py`: Safe PNG/JPEG decode, polarity check/inversion, `28×28` grayscale `float32` `[0.0, 1.0]`, tensor `(1, 28, 28, 1)`.
  - `noise_generator.py`: Seeded Gaussian noise matching training pipeline (`0.2 * N(0,1)` baseline) + clearly flagged experimental stress tests.
  - `postprocessing.py`: Prediction shape/finite validation, strict `[0.0, 1.0]` clipping, PNG encoding.
- `intelligence/`:
  - `model_manager.py`: Startup loading (`compile=False`), SHA-256 checksum, input/output shape check, warmup inference, readiness state.
  - `inference.py`: Threadpool-safe model inference (`asyncio.to_thread` + concurrency semaphore) with latency measurement.
  - `feature_extractor.py`: Real intermediate-model activation extraction for selected layers without fabricating channels or returning oversized raw tensors.
- `evaluation/`:
  - `metrics.py`: MSE, MAE, PSNR, SSIM (`scikit-image` / NumPy) strictly distinguishing reference-based quality from input-to-output delta.
  - `heatmap.py`: Residual error heatmap generation.
- `repositories/`: Read-only loaders for curated `data/samples/` and `data/benchmarks/` artifacts.
- `services/`: `ReconstructionService`, `NoiseService`, `ModelInfoService`, `SampleService`, `VisualizationService`.
- `api/v1/` & `schemas/` & `middleware/`: Route definitions, Pydantic v2 models, request IDs, CORS allowlist, rate limiting, and structured error handlers.

## Frontend Routes & Modules (`frontend/src/`)
- **Required Routes:** `/` (Home), `/studio` (Restoration Studio), `/intelligence-lab` (AI Intelligence Lab), `/benchmarks` (Model Benchmarks & Analytics), `/gallery` (Sample Gallery), `/about` (Architecture & Limitations).
- **Feature Modules:** `drawing-canvas`, `noise-simulator`, `restoration`, `intelligence-lab`, `analytics`.
- **Services:** Single centralized API client (`AbortController` cancellation, no hardcoded URLs).
