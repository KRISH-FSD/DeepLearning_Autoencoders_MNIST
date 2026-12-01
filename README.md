<div align="center">

<img src="./docs/assets/reconstruct-banner.svg" alt="Reconstruct AI — MNIST Denoising Autoencoder Studio" width="100%" />

<br />

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-2.21%20%7C%20Keras-FF6F00?style=for-the-badge&logo=tensorflow&logoColor=white)](https://www.tensorflow.org/)
[![React](https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev/)
[![Vite](https://img.shields.io/badge/Vite-8-646CFF?style=for-the-badge&logo=vite&logoColor=white)](https://vite.dev/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-v4-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white)](https://tailwindcss.com/)

**A production-oriented AI Image Restoration & Deep Learning Visualization Studio powered by a real pre-trained TensorFlow/Keras Convolutional Denoising Autoencoder.**

[Quick Start](#-step-by-step-local-setup) · [How It Works](#-how-the-autoencoder-works) · [Architecture](#-system-architecture) · [API Reference](#-rest-api-v1-reference) · [Testing & Benchmarks](#-verified-benchmarks--testing)

</div>

---

## ✨ What Is Reconstruct AI?

**Reconstruct AI** transforms a trained MNIST Convolutional Denoising Autoencoder (`models/Auto_digit_encoder.h5`) into an interactive, scientifically honest full-stack engineering studio. Every restoration, layer activation map, and quality metric is computed in real time by the backend neural network—zero mocked predictions or fabricated scores.

### Core Studio Modules

| Module | Route | What You Can Do |
|---|---|---|
| **Overview** | `/` | Inspect the autoencoder workflow, model capabilities, limitations, and live backend readiness status |
| **Restoration Studio** | `/studio` | Pick MNIST samples (`0–9`), draw digits on a touch/mouse HTML5 canvas, or upload PNG/JPEG files; simulate reproducible noise; scrub an interactive before/after slider; inspect pixels (`1×–2×` zoom + `28×28` grid); download restored PNGs |
| **AI Intelligence Lab** | `/intelligence-lab` | Click through all **9 verified Keras layers**, inspect the **`7×7×8` latent bottleneck**, and explore real channel-by-channel activation maps & ReLU sparsity |
| **Model Benchmarks** | `/benchmarks` | Inspect 20-epoch training & validation MSE loss curves extracted from `notebooks/Autoencoders.ipynb` plus seeded MNIST test-set noise sweeps (`σ = 0.0 → 0.5`) |
| **Sample Gallery** | `/gallery` | Browse 10 authentic MNIST test digits and jump directly into live studio inference |
| **About & Model Card** | `/about` | Review exact model topology, SHA-256 verification, and scientific guardrails |

---

## 🧠 How the Autoencoder Works

<div align="center">
  <img src="./docs/assets/autoencoder-flow.svg" alt="Animated Autoencoder Step-by-Step Pipeline" width="100%" />
</div>

### Step-by-Step Inference Pipeline

1. **Security & Format Validation (`core/security.py`):** Validates PNG/JPEG magic bytes, enforces the `5 MB` upload limit and `4096×4096` decompression-bomb cap, and rejects SVGs, executables, and untrusted `.h5` uploads.
2. **Preprocessing (`processing/preprocessing.py`):** Composites transparency onto black, auto-detects or applies polarity inversion (MNIST convention: white ink on black background), preserves aspect ratio while centering digits, and normalizes to `(1, 28, 28, 1)` `float32` in `[0.0, 1.0]`.
3. **Reproducible Noise Injection (`processing/noise_generator.py`):** Applies seeded Gaussian noise (`clip(x + σ · N(0, 1), 0, 1)`) matching `Autoencoders.ipynb`, plus clearly marked experimental stress tests (`salt_pepper`, `blur`, `occlusion`). The **exact previewed noisy tensor** is passed to inference.
4. **Singleton Model Inference (`intelligence/model_manager.py` & `inference.py`):** `Auto_digit_encoder.h5` is loaded once at worker startup (`compile=False`), warmed up, and executed inside `asyncio.to_thread` bounded by a concurrency semaphore.
5. **Post-processing & Evaluation (`processing/postprocessing.py` & `evaluation/`):** Clips `relu` outputs strictly to `[0.0, 1.0]` (verified necessary because raw `conv2d_9` activations can exceed `1.0`), generates colorized residual error heatmaps, and computes `MSE`, `MAE`, `PSNR`, and `SSIM` (`scikit-image`) **only when a clean reference image exists**.

### Verified Layer Topology (`models/Auto_digit_encoder.h5`)

- **SHA-256:** `ed683906df42a1d3641cdd2be99b06b20617928532eddced28529389abf1ad95`
- **Total Parameters:** `5,841` (all trainable) · **Runtime:** TensorFlow `2.21.0` / Keras `3.12.4`

| # | Layer Name | Type | Output Shape | Params | Stage |
|---:|---|---|---|---:|---|
| 1 | `conv2d_5` | `Conv2D` (32, 3×3, `relu`) | `(None, 28, 28, 32)` | 320 | Encoder |
| 2 | `max_pooling2d_2` | `MaxPooling2D` (2×2) | `(None, 14, 14, 32)` | 0 | Encoder |
| 3 | `conv2d_6` | `Conv2D` (8, 3×3, `relu`) | `(None, 14, 14, 8)` | 2,312 | Encoder |
| 4 | `max_pooling2d_3` | `MaxPooling2D` (2×2) | **`(None, 7, 7, 8)`** | 0 | **Latent Bottleneck** |
| 5 | `conv2d_7` | `Conv2D` (8, 3×3, `relu`) | `(None, 7, 7, 8)` | 584 | Decoder |
| 6 | `up_sampling2d_2` | `UpSampling2D` (2×2) | `(None, 14, 14, 8)` | 0 | Decoder |
| 7 | `conv2d_8` | `Conv2D` (32, 3×3, `relu`) | `(None, 14, 14, 32)` | 2,336 | Decoder |
| 8 | `up_sampling2d_3` | `UpSampling2D` (2×2) | `(None, 28, 28, 32)` | 0 | Decoder |
| 9 | `conv2d_9` | `Conv2D` (1, 3×3, `relu`) | `(None, 28, 28, 1)` | 289 | Output |

---

## 🏗 System Architecture

Reconstruct AI follows a **Layered Architecture + Modular Monolith** with strict unidirectional dependencies (`requirements.md` is the authoritative Single Source of Truth):

```mermaid
flowchart LR
    UI["React 19 + Vite + Tailwind\n(pages / features / components)"] -->|"HTTP /api/v1\n(centralized apiClient)"| API["FastAPI v1 Endpoints\n& Middleware"]
    API --> SVC["Application Services\n(Reconstruction, Noise, Visualization, Benchmarks)"]
    SVC --> PROC["Image Processing\n(NumPy & Pillow)"]
    SVC --> AI["AI Intelligence\n(ModelManager, Inference, FeatureExtractor)"]
    SVC --> EVAL["Evaluation Engine\n(MSE, MAE, PSNR, SSIM, Heatmap)"]
    SVC --> REPO["Repositories\n(MNIST Samples & Benchmarks)"]
    PROC & AI & EVAL & REPO --> CORE["Core Layer\n(Config, Security, Exceptions, Logging)"]
```

---

## 🚀 Step-by-Step Local Setup

### Prerequisites
- **Python 3.10+**
- **Node.js 20+** and **npm**

### Step 1: Clone & Configure Environment
```bash
git clone https://github.com/KRISH-FSD/DeepLearning_Autoencoders_MNIST.git
cd DeepLearning_Autoencoders_MNIST
cp .env.example .env
```

Key settings in `.env`:
- `MODEL_PATH=../models/Auto_digit_encoder.h5`
- `CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173`
- `VITE_API_BASE_URL=http://localhost:8000/api/v1`

### Step 2: Start the Backend API (Terminal 1)

**Windows PowerShell:**
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

**macOS / Linux:**
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

- **Swagger UI:** `http://127.0.0.1:8000/docs`
- **Readiness Probe:** `http://127.0.0.1:8000/api/v1/health/ready`

### Step 3: Start the Frontend Studio (Terminal 2)
```bash
cd frontend
npm install
npm run dev
```

Open **`http://localhost:5173`** and verify the header pill shows **Engine Ready**.

---

## 🔌 REST API (`/api/v1`) Reference

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/v1/health/live` | Worker liveness probe |
| `GET` | `/api/v1/health/ready` | Model load, shape verification & warmup readiness (`503` if unloaded) |
| `GET` | `/api/v1/model-info` | Verified layer graph, parameter counts, and SHA-256 version |
| `GET` | `/api/v1/samples` | Curated MNIST test digits (`0–9`) from `data/samples/` |
| `GET` | `/api/v1/benchmarks` | 20-epoch notebook loss curves + seeded 500-sample MNIST noise sweep |
| `POST` | `/api/v1/noise` | Reproducible noise preview (`multipart/form-data`) |
| `POST` | `/api/v1/reconstruct` | Full preprocessing, optional noise, real inference, metrics & error heatmap |
| `POST` | `/api/v1/activations` | Bounded (`<= 32` channels) intermediate feature map extraction |

Full request/response schemas live in [docs/api_contract.md](./docs/api_contract.md).

---

## 📊 Verified Benchmarks & Testing

### Measured Performance (CPU Runtime)
- **Cold Startup + Warmup:** `~7.78 s` | **Memory (RSS):** `~385 MB` steady state
- **Warm Model Inference:** `86.06 ms` mean (`98.26 ms` P95) | **`/reconstruct` API:** `96.67 ms` mean
- **Notebook Test MSE (`Autoencoders.ipynb`):** `0.004247` across `10,000` MNIST test digits

### Automated Verification Commands

```powershell
# Backend lint + unit & integration tests (31 passed, 1 E2E skipped by default)
cd backend
.\.venv\Scripts\python.exe -m ruff check app tests
.\.venv\Scripts\python.exe -m pytest tests -v

# Full-stack live Chromium Playwright E2E suite
$env:RUN_E2E='1'; .\.venv\Scripts\python.exe -m pytest tests/test_e2e_browser.py -v

# Frontend lint, Vitest component tests (13 passed), and production build
cd ..\frontend
npm run lint
npm test
npm run build
```

---

## ⚠️ Known Model Limitations & Scope
- **Domain-Specific:** Trained strictly on centered `28×28` white-on-black handwritten digits (MNIST). Not suitable for general photography, color scenes, face restoration, or super-resolution.
- **Noise Regime:** Trained on additive Gaussian noise (`σ = 0.2`). Salt-and-pepper, Gaussian blur, and cutout occlusion are experimental stress tests only.
- **Ground-Truth Evaluation:** `MSE`, `MAE`, `PSNR`, and `SSIM` are presented as restoration quality **only** when a clean reference exists; standalone noisy uploads report input-to-output delta separately.

---

## 📚 Project Documentation Index
- [requirements.md](./requirements.md) — Authoritative System Requirements
- [implementation_plan.md](./implementation_plan.md) — Phases 0–10 Execution Plan
- [AGENTS.md](./AGENTS.md) — Coding Agent Rules & Boundaries
- [docs/architecture.md](./docs/architecture.md) · [docs/api_contract.md](./docs/api_contract.md) · [docs/model_card.md](./docs/model_card.md)
- [docs/testing_report.md](./docs/testing_report.md) · [docs/security_audit.md](./docs/security_audit.md) · [docs/performance_report.md](./docs/performance_report.md) · [docs/deployment.md](./docs/deployment.md) · [docs/progress.md](./docs/progress.md)
