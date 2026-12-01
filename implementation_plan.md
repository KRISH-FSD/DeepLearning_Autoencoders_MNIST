# RECONSTRUCT AI — MASTER IMPLEMENTATION PLAN

> **Governance:** Read `requirements.md` and `AGENTS.md` before executing any phase. Follow `.agents/skills/frontend-design-and-engineering/SKILL.md` for all frontend design and engineering work.

## Execution Protocol

Before executing any phase:

1. Read `requirements.md`.
2. Read `AGENTS.md`.
3. Inspect the existing repository.
4. Review `docs/progress.md`.
5. Identify dependencies and potential conflicts.
6. Implement only the current approved phase.
7. Execute relevant tests.
8. Verify acceptance criteria.
9. Update project documentation.
10. Report completion status and blockers.

Do not proceed to the next phase when mandatory acceptance criteria fail.

---

## PHASE 0 — Requirements Establishment and Intelligence Audit

### Objective
Establish the technical foundation and verify the actual capabilities of the existing intelligence.

### Tasks
- [x] Create `requirements.md`.
- [x] Create `implementation_plan.md`.
- [x] Create `AGENTS.md`.
- [x] Inspect `notebooks/Autoencoders.ipynb`.
- [x] Locate the actual H5 model (`models/Auto_digit_encoder.h5`).
- [x] Identify TensorFlow and Keras compatibility.
- [x] Inspect model input and output shapes.
- [x] Identify preprocessing requirements.
- [x] Verify training noise generation.
- [x] Identify encoder, bottleneck and decoder layers.
- [x] Extract model parameter count.
- [x] Inspect available training history.
- [x] Perform a minimal real inference test.
- [x] Identify model limitations.
- [x] Create `docs/model_card.md`.
- [x] Create `docs/progress.md`.

### Deliverables
- Approved requirements specification (`requirements.md`).
- Approved implementation roadmap (`implementation_plan.md`).
- Agent governance instructions (`AGENTS.md`).
- Verified model card (`docs/model_card.md`).
- Model compatibility report (recorded in `docs/model_card.md`).

### Acceptance Criteria
- Actual model loads successfully.
- A valid sample produces a finite output of the expected shape.
- Model capabilities are documented.
- No unsupported AI capabilities are assumed.
- Missing model artifacts or compatibility issues are explicitly reported.

---

## PHASE 1 — Repository and Development Environment

### Objective
Establish a maintainable repository and reproducible development environment.

### Tasks
- [x] Initialize the project directory.
- [x] Establish the approved folder structure.
- [x] Place the trusted model in the root `models` directory (`models/Auto_digit_encoder.h5`).
- [x] Preserve the original notebook (`notebooks/Autoencoders.ipynb`).
- [x] Initialize React using Vite.
- [x] Initialize the Python virtual environment.
- [x] Install compatible backend dependencies.
- [x] Install frontend dependencies.
- [x] Create `.gitignore`.
- [x] Create `.env.example`.
- [x] Configure frontend and backend environment variables.
- [x] Configure formatting and linting.
- [x] Create development startup instructions.
- [x] Establish model artifact versioning strategy.

### Deliverables
- Working frontend development environment.
- Working backend development environment.
- Dependency manifests (`backend/requirements.txt`, `frontend/package.json`).
- Initial `README.md`.

### Acceptance Criteria
- Frontend starts successfully.
- Backend starts successfully.
- Dependencies install reproducibly.
- Model path is configurable.
- No secrets are committed.
- The original model remains unchanged.

---

## PHASE 2 — FastAPI Backend Foundation

### Objective
Implement the backend infrastructure before introducing AI business logic.

### Tasks
- [x] Create FastAPI application entry point (`backend/app/main.py`).
- [x] Configure application lifespan management.
- [x] Implement centralized settings (`backend/app/core/config.py`).
- [x] Establish versioned API router (`backend/app/api/v1/router.py`).
- [x] Implement request and response schemas (`backend/app/schemas/`).
- [x] Implement structured exception handling (`backend/app/core/exceptions.py`).
- [x] Implement request identifiers (`backend/app/middleware/`).
- [x] Configure structured logging (`backend/app/core/logging.py`).
- [x] Configure environment-specific CORS.
- [x] Implement file validation (`backend/app/core/security.py`).
- [x] Implement upload and decoded image limits.
- [x] Establish rate limiting.
- [x] Establish bounded inference concurrency.
- [x] Implement liveness endpoint (`GET /api/v1/health/live`).
- [x] Implement readiness endpoint (`GET /api/v1/health/ready`).
- [x] Create backend test infrastructure (`backend/tests/`).

### Deliverables
- Modular FastAPI application.
- Configuration management.
- Security middleware and validation.
- Structured error responses.
- Health endpoints.

### Acceptance Criteria
- API documentation is accessible (`/docs`, `/openapi.json`).
- Liveness endpoint works.
- Readiness reflects actual model availability.
- Invalid requests receive appropriate status codes.
- Unexpected errors do not expose stack traces.
- Backend foundation tests pass.

---

## PHASE 3 — AI Intelligence and Image Processing Engine

### Objective
Integrate the existing H5 intelligence into a reusable inference pipeline.

### Tasks
#### Model Manager (`backend/app/intelligence/model_manager.py`)
- [x] Resolve configured model path.
- [x] Load the trusted model during startup.
- [x] Validate input and output shapes.
- [x] Perform warmup inference.
- [x] Maintain readiness state.
- [x] Extract verified metadata.
- [x] Record model version or checksum.

#### Preprocessing Engine (`backend/app/processing/preprocessing.py`)
- [x] Safely decode images.
- [x] Convert to the expected color mode.
- [x] Correct pixel polarity where required.
- [x] Preserve aspect ratio where practical.
- [x] Center handwritten digits where required.
- [x] Resize to the verified input dimensions (`28×28`).
- [x] Normalize pixel values (`[0.0, 1.0]`).
- [x] Generate the required tensor shape (`(1, 28, 28, 1)` `float32`).

#### Noise Engine (`backend/app/processing/noise_generator.py`)
- [x] Implement training-compatible Gaussian noise.
- [x] Validate noise intensity.
- [x] Implement reproducible noise generation (seeded).
- [x] Clip corrupted pixel values (`[0.0, 1.0]`).
- [x] Preserve the exact corrupted input used for inference.

#### Inference Engine (`backend/app/intelligence/inference.py`)
- [x] Accept validated model-compatible tensors.
- [x] Execute real model inference.
- [x] Measure inference duration.
- [x] Validate prediction shape.
- [x] Validate finite output values.
- [x] Handle model execution failures.

#### Post-processing Engine (`backend/app/processing/postprocessing.py`)
- [x] Convert prediction into image format (clipping `relu` output to `[0.0, 1.0]`).
- [x] Preserve model output resolution.
- [x] Generate display-ready image output.
- [x] Support reconstructed image export.

### Deliverables
- Model manager, preprocessing engine, noise simulation engine, inference engine, post-processing engine.

### Acceptance Criteria
- Model is loaded once per worker.
- Valid sample inference succeeds.
- Preprocessing matches the verified training pipeline.
- Noise generation is reproducible.
- Prediction results are generated by the actual model.
- Invalid inputs are rejected.
- Model and processing tests pass.

---

## PHASE 4 — Application Services and API Contracts

### Objective
Expose the intelligence through stable and maintainable REST APIs.

### Tasks
- [x] Implement `ReconstructionService`.
- [x] Implement `NoiseService`.
- [x] Implement `ModelInfoService`.
- [x] Implement `SampleService`.
- [x] Implement repository access for approved samples (`data/samples/`).
- [x] Define API request schemas.
- [x] Define API response schemas.
- [x] Implement reconstruction endpoint (`POST /api/v1/reconstruct`).
- [x] Implement noise simulation endpoint (`POST /api/v1/noise`).
- [x] Implement model metadata endpoint (`GET /api/v1/model-info`).
- [x] Implement sample gallery endpoint (`GET /api/v1/samples`).
- [x] Document API contracts (`docs/api_contract.md`).
- [x] Implement endpoint integration tests.

### Reconstruction Response Requirements
Return applicable fields for:
- Request identifier, model version, original/preprocessed image, exact corrupted input, reconstructed image, input/output shapes, noise parameters, inference duration, total processing duration, reference availability, evaluation metrics when available, warnings and limitations.

### Acceptance Criteria
- Frontend-independent API testing succeeds.
- Actual inference results are returned.
- API routes delegate to services.
- Error responses follow the documented contract.
- Image transport format is documented.
- API integration tests pass.

---

## PHASE 5 — Frontend Foundation and Design System

### Objective
Build a reusable, responsive frontend foundation.

### Tasks
- [x] Configure React Router.
- [x] Establish application layout.
- [x] Create navigation components.
- [x] Establish global design tokens.
- [x] Configure typography and color palette.
- [x] Implement reusable buttons, cards, inputs and sliders.
- [x] Implement loading indicators.
- [x] Implement empty and error states.
- [x] Implement centralized API client.
- [x] Configure backend API URL.
- [x] Implement responsive navigation.
- [x] Implement homepage.
- [x] Implement reduced-motion support.
- [x] Establish frontend testing infrastructure.

### Required Routes
- `/`
- `/intelligence-lab`
- `/benchmarks`

### Acceptance Criteria
- Navigation works.
- All page routes render.
- Frontend is responsive.
- Design tokens are consistently applied.
- Backend URLs are centralized.
- No fake inference is presented as real AI.
- Frontend builds successfully.

---

## PHASE 6 — Interactive Restoration Studio

### Objective
Deliver the primary end-to-end user experience.

### Tasks
#### Input Module
- [x] Build drag-and-drop upload, image selection, image preview, client-side validation, sample image selection.
#### Drawing Canvas
- [x] Implement mouse and touch drawing, brush size controls, erase and clear actions, blank canvas detection, export canvas image.
#### Noise Simulator
- [x] Implement noise intensity slider, enable/disable control, new realization, reset, backend preview connection, debouncing, preserve exact previewed noise for reconstruction.
#### Reconstruction Interface
- [x] Connect reconstruction API, request state management, prevent duplicate submissions, loading animation, failure/retry states, display actual reconstructed image.
#### Comparison Module
- [x] Implement side-by-side comparison, interactive comparison slider, image zoom, pixel inspection, output download.

### Acceptance Criteria
- Upload-to-reconstruction, drawing-to-reconstruction, and sample-to-reconstruction workflows work.
- Noise preview matches inference input; results come from backend.
- Mobile drawing/interaction works; invalid files receive meaningful errors; stale responses cannot overwrite newer results.

---

## PHASE 7 — AI Intelligence Lab

### Objective
Expose the internal behavior of the trained autoencoder.

### Tasks
- [x] Extract actual model layer metadata, identify encoder/decoder boundaries and latent representation (`max_pooling2d_3`, `7×7×8`).
- [x] Create intermediate-output Keras model where compatible, implement feature extraction, validate requested layer IDs, limit channel counts and payload sizes, convert activation maps to images.
- [x] Implement `VisualizationService` and `POST /api/v1/activations`.
- [x] Build interactive architecture diagram, selectable layer visualization, feature map gallery, latent representation, output shapes/parameter counts, layer descriptions, integrated with selected inputs.

### Acceptance Criteria
- Architecture matches actual model; layer selection returns real activations for selected input; payload sizes bounded; unsupported layers handled safely; zero fabricated architecture info.

---

## PHASE 8 — Evaluation and Model Analytics

### Objective
Provide scientifically meaningful model evaluation and performance visualization.

### Tasks
- [x] Implement MSE, MAE, PSNR, SSIM (`scikit-image`), zero-error & non-finite guards, reconstruction error heatmap.
- [x] Calculate noisy-input and reconstructed-output quality against clean reference (and improvement delta), distinguish inference vs. total request time.
- [x] Extract verified training history, evaluate documented MNIST test subset/full set, save benchmark results (`data/benchmarks/`), expose `GET /api/v1/benchmarks`.
- [x] Build evaluation dashboard, Recharts training/validation loss charts, model benchmark page, reference-unavailable states.

### Acceptance Criteria
- Metrics match validated reference calculations; clean reference availability strictly enforced; zero fabricated accuracy percentages; heatmaps represent pixel differences; benchmark results reproducible; charts use actual training history.

---

## PHASE 9 — Testing, Security and Performance Hardening

### Objective
Prepare the application for public deployment.

### Tasks
- [x] Complete backend unit & integration tests, frontend component tests, and Playwright E2E tests (model unavailable, malformed/oversized images, blank canvas, invalid noise, concurrent requests, stale responses).
- [x] Verify image format validation, size/dimension limits, rate limiting, inference concurrency limits, production CORS, security headers, secret exclusion, temp image cleanup.
- [x] Benchmark cold startup, warm inference, end-to-end latency, memory, concurrent requests; optimize feature map payloads & frontend bundle (`React.lazy` + chunk splitting).
- [x] Verify keyboard navigation, contrast, accessible labels, reduced-motion, mobile/tablet/desktop usability.

### Acceptance Criteria
- Mandatory tests pass; no critical security defects; performance characteristics documented; resource limits work; production builds succeed.

---

## PHASE 10 — Deployment and Release

### Objective
Deploy a working, documented and maintainable public application.

### Tasks
- [x] Prepare production `backend/Dockerfile` & Docker build context (`models/` + `data/` included). *(Local Docker daemon unavailable on host; verified in CI workflow.)*
- [x] Pin compatible dependencies, configure production env vars, Vercel (`frontend/vercel.json`), Railway deployment guide, HTTPS/CORS/healthcheck/worker docs.
- [x] Configure GitHub Actions CI (`ruff`, `pytest`, model smoke test, `oxlint`, `vitest`, `vite build`, Docker build).
- [x] Finalize `README.md`, `docs/architecture.md`, `docs/api_contract.md`, `docs/model_card.md`, `docs/testing_report.md`, `docs/security_audit.md`, `docs/performance_report.md`, and `docs/deployment.md`.
- [ ] Execute live external deployment on Vercel & Railway *(awaiting explicit owner approval for external hosting)*.

### Acceptance Criteria
- Public frontend accessible; production backend ready; real inference, upload/drawing/sample, feature maps, and metrics work; HTTPS & secure config active; deployment/rollback documented.

---

## Final Release Gate
Project is production-ready only when all mandatory phases pass, H5 compatibility is verified, all core workflows and tests pass, critical defects are resolved, model limitations are visible to users, security/performance checks complete, and docs match the implementation.

## Phase Completion Report Format
For every completed phase, report:
- Phase number and name | Implementation status | Completed tasks | Created files | Modified files | Tests executed | Test results | Acceptance criteria status | Known limitations | Blockers | Deviations from requirements | Recommended next phase.
