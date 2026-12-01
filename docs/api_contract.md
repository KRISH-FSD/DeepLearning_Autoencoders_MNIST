# API Contract — `/api/v1`

Base URL: `/api/v1`  
Transport: `multipart/form-data` (supports PNG/JPEG file upload, `sample_id`, or `image_base64`).

## Standardized Error Envelope

All 4xx/5xx errors return structured JSON without stack traces:

```json
{
  "error": {
    "code": "INVALID_IMAGE",
    "message": "Uploaded file is not a valid PNG or JPEG image.",
    "details": {},
    "request_id": "req_01abc..."
  }
}
```

---

## Implemented Endpoints (Phases 2, 4, 7 & 8)

All 8 `/api/v1` endpoints defined in `requirements.md` §7 are now active:
- `GET /api/v1/health/live`, `GET /api/v1/health/ready`
- `GET /api/v1/model-info`, `GET /api/v1/samples`, `GET /api/v1/benchmarks`
- `POST /api/v1/noise`, `POST /api/v1/reconstruct`, `POST /api/v1/activations`

### 1. `GET /api/v1/health/live`

Lightweight liveness probe confirming the FastAPI process is responsive (`200 OK`).

```json
{ "status": "alive" }
```

### 2. `GET /api/v1/health/ready`

Readiness probe verifying model load state, shape validation, and warmup completion (`503` if model is not ready).

```json
{
  "status": "ready",
  "model_loaded": true,
  "warmup_completed": true,
  "model_name": "Auto_digit_encoder.h5",
  "model_version": "sha256:ed683906df42",
  "checksum_sha256": "ed683906df42a1d3641cdd2be99b06b20617928532eddced28529389abf1ad95",
  "input_shape": [28, 28, 1],
  "output_shape": [28, 28, 1],
  "error": null
}
```

### 3. `GET /api/v1/model-info`

Returns verified layer topology, parameter counts, and metadata extracted from the loaded model (`503` if unloaded).

```json
{
  "model_name": "Auto_digit_encoder.h5",
  "model_version": "sha256:ed683906df42",
  "checksum_sha256": "...",
  "framework": "TensorFlow/Keras 3.12.4",
  "total_params": 5841,
  "trainable_params": 5841,
  "input_shape": [28, 28, 1],
  "output_shape": [28, 28, 1],
  "bottleneck_layer": "max_pooling2d_3",
  "bottleneck_shape": [7, 7, 8],
  "layers": [
    {
      "index": 0,
      "name": "conv2d_5",
      "type": "Conv2D",
      "stage": "encoder",
      "output_shape": [28, 28, 32],
      "params": 320,
      "description": "Extracts 32 spatial feature maps from the 28x28x1 grayscale digit."
    }
  ]
}
```

### 4. `GET /api/v1/samples`

Lists curated MNIST test samples stored in `data/samples/`.

```json
{
  "samples": [
    {
      "id": "mnist_test_0",
      "label": "0",
      "source": "mnist_test",
      "test_index": 3,
      "preview_base64": "data:image/png;base64,..."
    }
  ]
}
```

### 5. `POST /api/v1/noise`

Generates a reproducible corrupted image preview (`multipart/form-data`).

- **Form Fields:** `file` (PNG/JPEG) OR `sample_id` OR `image_base64`; `noise_type` (`gaussian`, `none`, or experimental `salt_pepper`, `blur`, `occlusion`), `intensity` (`0.0`–`1.0`), `seed` (`int | null`), `invert` (`bool | null`).
- **Response:**

```json
{
  "request_id": "req_...",
  "original_preview_base64": "data:image/png;base64,...",
  "preprocessed_base64": "data:image/png;base64,...",
  "corrupted_base64": "data:image/png;base64,...",
  "polarity_inverted": false,
  "noise_type": "gaussian",
  "intensity": 0.2,
  "seed": 42,
  "experimental_mode": false
}
```

### 6. `POST /api/v1/reconstruct`

Executes preprocessing, optional noise simulation, real model inference, and post-processing (`multipart/form-data`).

- **Form Fields:** `file` OR `sample_id` OR `image_base64`; `noise_enabled` (`bool`, default `true`), `noise_type`, `intensity`, `seed`, `invert`, `has_clean_reference` (`bool | null`).
- **Response:**

```json
{
  "request_id": "req_...",
  "model_version": "sha256:ed683906df42",
  "input_shape": [28, 28, 1],
  "output_shape": [28, 28, 1],
  "polarity_inverted": false,
  "original_preview_base64": "data:image/png;base64,...",
  "preprocessed_base64": "data:image/png;base64,...",
  "corrupted_base64": "data:image/png;base64,...",
  "reconstructed_base64": "data:image/png;base64,...",
  "noise_params": {
    "enabled": true,
    "noise_type": "gaussian",
    "intensity": 0.2,
    "seed": 42,
    "experimental_mode": false
  },
  "timing": { "inference_ms": 14.2, "total_ms": 22.8 },
  "has_clean_reference": true,
  "reference_notice": "...",
  "evaluation_metrics": null,
  "warnings_and_limitations": ["..."]
}
```

---

## Scheduled Endpoints (Later Phases — Not Yet Implemented)

- `POST /api/v1/activations` — Scheduled for **Phase 7 (AI Intelligence Lab)**
- `GET /api/v1/benchmarks` & quantitative evaluation metrics (`MSE`, `MAE`, `PSNR`, `SSIM`, residual heatmap) — Scheduled for **Phase 8 (Evaluation and Model Analytics)**
