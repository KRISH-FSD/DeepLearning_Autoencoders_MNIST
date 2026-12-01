# RECONSTRUCT AI — MASTER SOFTWARE REQUIREMENTS

## 1. Document Authority

This document is the authoritative software requirements specification for Reconstruct AI.

All developers and AI coding agents must read, understand and comply with this document before implementing, modifying, refactoring or deleting any project component.

The agent must not introduce architectural changes, new frameworks, unnecessary dependencies or unsupported AI capabilities without explicit approval.

When requirements conflict with existing code, the agent must identify the conflict, assess its impact and resolve it according to the approved requirements.

## 2. Project Objective

Develop a production-oriented, interactive AI Image Restoration and Deep Learning Visualization Studio using an existing trained autoencoder model.

The application must demonstrate:

- Image reconstruction using a trained deep learning model.
- Interactive handwritten digit generation.
- Configurable image corruption and noise simulation.
- Before-and-after reconstruction comparison.
- Neural network architecture visualization.
- Intermediate feature map visualization.
- Latent representation visualization.
- Reconstruction quality evaluation.
- Model performance analytics.
- End-to-end AI model integration and deployment.

The application must provide actual AI inference rather than simulated or hardcoded reconstruction results.

## 3. Approved Technology Stack

### Frontend

- React
- Vite
- JavaScript
- Tailwind CSS
- React Router
- Framer Motion
- HTML Canvas API
- Recharts or an approved charting library
- Native Fetch API or Axios, using one centralized API client

### Backend

- Python
- FastAPI
- Uvicorn
- Pydantic
- Pydantic Settings
- NumPy
- Pillow
- OpenCV where necessary
- Scikit-image for supported image evaluation metrics

### Artificial Intelligence

- TensorFlow
- Keras
- Existing trained H5 autoencoder model (`models/Auto_digit_encoder.h5`)

### Testing

- Pytest
- FastAPI TestClient or HTTPX
- Vitest
- React Testing Library
- Playwright for end-to-end testing

### Infrastructure

- Git and GitHub
- GitHub Actions
- Vercel for frontend deployment
- Railway or an equivalent compatible backend hosting platform

*(Note: Containerization / Docker is omitted for local feature-driven development per project owner approval.)*

All dependency versions must be compatible with the existing trained model and Python runtime.

## 4. Architectural Requirements

The application must follow a layered architecture with modular monolithic backend design.

The approved logical layers are:

1. Presentation Layer
2. API and Communication Layer
3. Security and Validation Layer
4. Application and Service Layer
5. Image Processing Layer
6. AI Inference Layer
7. Post-processing and Evaluation Layer
8. Data and Storage Layer

Cross-cutting components:

- Configuration management
- Exception handling
- Logging
- Observability
- Automated testing
- Model lifecycle management
- Deployment infrastructure

### Dependency Rules

- The frontend communicates with the backend exclusively through approved API contracts.
- API endpoints must delegate application operations to service classes or service functions.
- Services coordinate image processing, inference, evaluation and repository operations.
- Image processing modules must not depend on HTTP request objects.
- AI inference modules must not depend on frontend components or API endpoints.
- Evaluation modules must remain independently testable.
- Storage operations must be separated from business logic.
- Circular dependencies are prohibited.

## 5. Model Management Requirements

The existing trained intelligence file must reside in the root `models` directory (`models/Auto_digit_encoder.h5`).

The model manager must:

- Resolve the model path using centralized configuration.
- Verify model file existence.
- Load the trusted model during application startup.
- Validate model input and output shapes.
- Verify framework compatibility.
- Perform a controlled warmup inference.
- Maintain model readiness status.
- Expose verified model metadata.
- Record the model version or file checksum.
- Reuse the loaded model within each backend worker.
- Handle loading and inference failures gracefully.

The agent must inspect the training notebook (`notebooks/Autoencoders.ipynb`) and actual H5 model (`models/Auto_digit_encoder.h5`) before finalizing preprocessing, architecture visualization or inference contracts.

Verified model signature (`Auto_digit_encoder.h5`):
- Input shape: `(None, 28, 28, 1)` `float32` normalized to `[0.0, 1.0]`
- Output shape: `(None, 28, 28, 1)` `float32` (`relu` final activation — must be clipped to `[0.0, 1.0]`)
- Total parameters: 5,841 across 9 layers (`conv2d_5` → `max_pooling2d_2` → `conv2d_6` → `max_pooling2d_3` [bottleneck `7×7×8`] → `conv2d_7` → `up_sampling2d_2` → `conv2d_8` → `up_sampling2d_3` → `conv2d_9`)

The original model file must not be modified, overwritten, retrained or replaced without explicit approval.

Do not deserialize untrusted user-uploaded model files.

## 6. Functional Requirements

### FR-01: Homepage

The homepage must contain:

- Project introduction.
- Interactive demonstration or clearly labelled demonstration preview.
- Explanation of the autoencoder workflow.
- Restoration Studio entry point.
- Intelligence Lab entry point.
- Model capabilities and limitations.
- Responsive navigation.

### FR-02: Restoration Studio

Users must be able to provide images through:

- Image upload.
- Drag-and-drop upload.
- Handwritten digit drawing canvas.
- Built-in MNIST sample gallery.

The interface must provide:

- Input image preview.
- Model-compatible image preview.
- Noise controls.
- Reconstruction action.
- Reset functionality.
- Output image display.
- Before-and-after comparison.
- Reconstructed image download.

### FR-03: Drawing Canvas

The drawing canvas must support:

- Mouse and touch input.
- Drawing and erasing.
- Configurable brush size.
- Undo where practical.
- Clear canvas.
- Blank canvas detection.
- Image export.
- Correct conversion to the model's expected pixel polarity and input shape.

### FR-04: Noise Simulation

The application must support Gaussian noise simulation consistent with the training pipeline.

Users must be able to:

- Enable or disable noise simulation.
- Adjust noise intensity.
- Generate a new noise realization.
- Reset noise parameters.
- Preview the corrupted image.
- Reconstruct the exact previewed noisy image.

Noise generation must support reproducibility using a seed or an equivalent mechanism.

Additional noise types may be implemented as experimental stress tests only.

Unsupported corruption types must not be advertised as reliably restorable.

### FR-05: AI Reconstruction

The reconstruction pipeline must:

1. Receive and validate input.
2. Decode the image safely.
3. Apply verified preprocessing.
4. Apply optional noise simulation.
5. Construct a model-compatible tensor.
6. Execute actual model inference.
7. Validate prediction shape and numerical values.
8. Convert the prediction into a displayable image.
9. Calculate applicable evaluation metrics.
10. Return structured results.

The system must distinguish original input, preprocessed input, corrupted input and reconstructed output.

### FR-06: Interactive Comparison

The result interface must provide:

- Side-by-side image comparison.
- Interactive before-and-after slider.
- Image zoom.
- Original-resolution or pixel-grid inspection.
- Download functionality.

Displayed images must be correctly labelled.

### FR-07: AI Intelligence Lab

The Intelligence Lab must provide:

- Verified model architecture.
- Encoder visualization.
- Bottleneck or latent representation visualization.
- Decoder visualization.
- Layer selection.
- Intermediate activation maps.
- Layer output shapes.
- Parameter counts.
- Layer descriptions.

Architecture information must be extracted from the actual loaded model wherever possible.

The visualization must not fabricate neural network layers, dimensions or activation values.

Animated inference stages must be identified as conceptual unless connected to actual backend execution events.

### FR-08: Evaluation Dashboard

The evaluation dashboard must support:

- Mean Squared Error.
- Mean Absolute Error.
- Peak Signal-to-Noise Ratio.
- Structural Similarity Index.
- Inference latency.
- End-to-end processing latency.
- Reconstruction error heatmap.

Reference-based restoration metrics must only be presented as quality measurements when a valid clean reference image is available.

When no clean reference exists, the system must explicitly communicate that restoration quality cannot be objectively measured against ground truth.

Input-to-output differences may be displayed separately but must not be represented as true restoration accuracy.

Classification accuracy must not be presented as image reconstruction accuracy.

### FR-09: Model Benchmark Dashboard

The benchmark dashboard must display verified information about:

- Training dataset.
- Model architecture.
- Training configuration.
- Training loss.
- Validation loss.
- Model parameter count.
- Test dataset evaluation.
- Model limitations.

Training history must originate from actual notebook outputs or saved training artifacts.

Missing metrics must be marked unavailable rather than fabricated.

### FR-10: Sample Gallery

The sample gallery must provide a representative collection of handwritten digits.

Each sample must support:

- Original image preview.
- Selection for reconstruction.
- Optional noise simulation.
- Actual inference.
- Reference-based evaluation.

Use test samples for benchmark demonstrations where available.

## 7. API Requirements

All application endpoints must use the `/api/v1` prefix.

Required endpoints:

- `GET /api/v1/health/live`
- `GET /api/v1/health/ready`
- `GET /api/v1/model-info`
- `GET /api/v1/samples`
- `GET /api/v1/benchmarks`
- `POST /api/v1/noise`
- `POST /api/v1/reconstruct`
- `POST /api/v1/activations`

Evaluation may be included within the reconstruction response or exposed through a dedicated endpoint when justified.

Every endpoint must have:

- Explicit request and response schemas.
- Input validation.
- Appropriate HTTP status codes.
- Structured error responses.
- API documentation.
- Request identifiers where applicable.

Image upload endpoints must use `multipart/form-data` or another explicitly documented image transport format.

Do not return unnecessary large activation tensors or duplicate image data.

## 8. Frontend Engineering Requirements

The frontend must follow feature-based modular organization.

Required standards:

- Reusable UI components.
- Centralized API client.
- Centralized environment configuration.
- Consistent design tokens.
- Responsive layouts.
- Accessible interactive controls.
- Proper loading, success, empty and error states.
- Request cancellation or stale-response protection.
- Cleanup of temporary object URLs and event listeners.
- Prevention of duplicate inference requests.
- Mobile and desktop compatibility.

The frontend must not contain TensorFlow model execution logic unless a separate client-side inference architecture is explicitly approved.

Do not hardcode backend URLs inside components.

Do not display fake progress percentages.

## 9. UI and UX Requirements

The application should use a modern AI laboratory visual identity.

Recommended design:

- Dark charcoal or deep navy background.
- Purple and cyan accent colors.
- Controlled glassmorphism.
- Subtle gradients.
- Neural network-inspired visual elements.
- Interactive image comparison.
- Smooth, purposeful animations.
- Consistent typography and spacing.

Visual design must prioritize readability, usability and performance.

The interface must not be overloaded with unnecessary animations, decorative cards or unrelated content.

Support keyboard navigation and reduced-motion preferences.

All frontend design and refinement work must follow `.agents/skills/frontend-design-and-engineering/SKILL.md`.

## 10. Security Requirements

The backend must implement:

- File size limits.
- Decoded image dimension limits.
- Actual image format validation.
- Corrupted image rejection.
- Safe image decoding.
- Rate limiting.
- Inference concurrency limits.
- Request timeouts where applicable.
- Configured CORS allowlist.
- Safe exception responses.
- Environment-based configuration.
- Protection against resource exhaustion.

Initial supported upload formats should be PNG and JPEG.

SVG, executable files, arbitrary archives and user-uploaded model files must not be accepted.

Uploaded images must not be permanently stored by default.

Sensitive information, uploaded image content and stack traces must not be exposed through public responses or logs.

CORS must not be treated as an authentication or authorization mechanism.

## 11. Performance Requirements

The system must:

- Load the model once per backend worker.
- Avoid unnecessary repeated inference.
- Avoid unnecessary image conversions.
- Limit feature map response sizes.
- Bound concurrent model execution.
- Measure actual inference and API latency.
- Avoid blocking the asynchronous server event loop with heavy synchronous inference.
- Clean up temporary resources.
- Use appropriately sized frontend image previews.

Performance targets must be established through real benchmarking on the selected deployment infrastructure.

Do not claim unverified latency, throughput or accuracy guarantees.

## 12. Data Management Requirements

The root `models` directory stores trusted trained model artifacts.

The `data` directory stores approved sample images and benchmark artifacts.

User-provided images should be processed in memory whenever practical.

A database is not required for the initial release.

Authentication, user accounts, persistent reconstruction history and cloud image storage are outside the initial scope.

## 13. Testing Requirements

Mandatory tests include:

### Unit Tests

- Image preprocessing.
- Pixel normalization.
- Tensor shape conversion.
- Noise generation.
- Noise reproducibility.
- Prediction post-processing.
- Metric calculation.
- File validation.

### Integration Tests

- Model startup.
- Actual model inference.
- Model metadata extraction.
- Reconstruction API.
- Activation extraction API.
- Invalid image handling.
- Model unavailable handling.

### Frontend Tests

- Image upload.
- Drawing canvas.
- Noise controls.
- Loading states.
- Error states.
- Result rendering.
- Comparison controls.

### End-to-End Tests

- Select sample → apply noise → reconstruct → inspect result.
- Draw digit → reconstruct → download.
- Upload invalid file → receive safe validation error.
- Select model layer → inspect actual feature maps.

A phase is not complete until its mandatory tests and acceptance criteria pass.

## 14. Logging and Observability

Use centralized structured logging.

Record:

- Application startup status.
- Model loading status.
- Request identifiers.
- API response status.
- Request duration.
- Inference duration.
- Validation failures.
- Unexpected exceptions.
- Model readiness.

Do not log uploaded images, sensitive payloads or secrets.

## 15. Deployment Requirements

The frontend and backend must be independently deployable.

The backend must include:

- Reproducible dependency installation.
- Environment variable configuration.
- Model artifact availability.
- Liveness and readiness endpoints.
- Controlled worker configuration.

*(Docker configuration is omitted for local feature testing per project owner directive.)*

The frontend must use an environment-configured backend API URL.

CI must execute relevant linting, tests and build checks before deployment.

Production deployment must use HTTPS.

## 16. Mandatory DO Rules

The coding agent MUST:

- Read `requirements.md` and `implementation_plan.md` before coding.
- Inspect existing files before modifying them.
- Verify the actual model before assuming its capabilities.
- Follow the approved architecture.
- Maintain separation of concerns.
- Use meaningful naming conventions.
- Implement reusable modules.
- Preserve existing working functionality.
- Handle errors explicitly.
- Validate external inputs.
- Write tests for new functionality.
- Document API contracts.
- Use environment variables for configuration.
- Keep dependencies minimal and justified.
- Complete one implementation phase at a time.
- Run relevant tests before marking a phase complete.
- Update `docs/progress.md` after each phase.
- Report blockers, failures and deviations.
- Obtain approval before significant scope or architecture changes.

## 17. Strict DON'T Rules

The coding agent MUST NOT:

- Modify the original trained model without approval.
- Retrain the model automatically.
- Assume the model supports general photograph restoration.
- Fabricate model predictions or performance metrics.
- Hardcode fake feature maps.
- Hardcode model architecture dimensions without verification.
- Place business logic directly inside API routes.
- Place all backend functionality inside `main.py`.
- Place the entire frontend inside `App.jsx`.
- Create oversized, multi-responsibility components.
- Duplicate preprocessing or inference logic.
- Load the model on every request.
- Expose secrets to the frontend.
- Disable security validation to make tests pass.
- Use unrestricted production CORS configuration.
- Store user images permanently without approval.
- Introduce unnecessary databases, microservices or message brokers.
- Introduce dependencies without justification.
- Suppress exceptions silently.
- Remove existing functionality without approval.
- Claim a feature is complete when it is untested.
- Continue past a blocking acceptance failure.

## 18. Initial Scope Exclusions

The following are not part of the initial implementation:

- General photograph deblurring.
- Face restoration.
- Image super-resolution.
- Image colorization.
- Automatic model retraining.
- User authentication.
- Payment integration.
- Persistent user history.
- Microservices.
- Kubernetes.
- Distributed inference.
- Redis and Celery.

These features require separate requirements and approval.

## 19. Definition of Done

A feature is complete only when:

- Functional requirements are satisfied.
- Architecture rules are followed.
- Actual model behavior is verified where relevant.
- Error handling is implemented.
- Security requirements are satisfied.
- Required tests pass.
- Documentation is updated.
- No known blocking defects remain.

## 20. Change Management

Requirements must not be silently modified.

Any proposed deviation must document:

- Reason for the change.
- Affected components.
- Architectural impact.
- Security and performance impact.
- Testing requirements.
- Migration requirements where applicable.

Major deviations require explicit project owner approval.
