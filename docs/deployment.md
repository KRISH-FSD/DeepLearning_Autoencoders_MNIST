# Deployment & Operations Guide — Reconstruct AI

## 1. Hosting Compatibility Assessment

| Component | Recommended Target | Resource Requirements & Constraints |
|---|---|---|
| **Frontend** | Vercel (`frontend/vercel.json`) | Static Vite SPA (`~810 kB` total assets across split chunks). Works cleanly on Vercel Hobby/Pro with `VITE_API_BASE_URL` pointing to the HTTPS backend URL. |
| **Backend** | Railway (Docker `backend/Dockerfile`) | TensorFlow 2.21.0 + Python worker uses `~385 MB` RSS at steady state (`~380 MB` after startup). **512 MB free-tier containers risk OOM under concurrent requests.** Provision **>= 1 GB RAM (2 GB recommended)** and **1–2 vCPU**, with `WEB_CONCURRENCY=1` per container replica. |
| **Docker Image Size** | `python:3.10-slim` + TF CPU | Expect `~1.5–2.2 GB` compressed/uncompressed container image due to `tensorflow` + `scikit-image` wheels. Set Railway healthcheck timeout/start-period >= `30s` to accommodate `~7.8 s` cold startup. |

---

## 2. Production Environment Variables

### Backend (Railway / Container Env)
```env
APP_NAME=Reconstruct AI
APP_ENV=production
LOG_LEVEL=INFO
API_V1_PREFIX=/api/v1
MODEL_PATH=/app/models/Auto_digit_encoder.h5
SAMPLES_DIR=/app/data/samples
BENCHMARKS_DIR=/app/data/benchmarks
MAX_UPLOAD_BYTES=5242880
MAX_IMAGE_DIMENSION=4096
ALLOWED_IMAGE_FORMATS=PNG,JPEG
RATE_LIMIT_PER_MINUTE=60
MAX_CONCURRENT_INFERENCE=4
INFERENCE_TIMEOUT_SECONDS=10.0
WEB_CONCURRENCY=1
CORS_ORIGINS=https://your-reconstruct-ai.vercel.app
```
*(Note: Wildcard `*` in `CORS_ORIGINS` is blocked by `Settings` when `APP_ENV=production`.)*

### Frontend (Vercel Env)
```env
VITE_API_BASE_URL=https://your-backend-service.up.railway.app/api/v1
```

---

## 3. Deployment Steps (Execute Only After Approval)

### Step A: Backend on Railway
1. Connect GitHub repository to Railway; set **Dockerfile Path** to `backend/Dockerfile` and **Docker Context** to repository root `.` (so `models/` and `data/` are included in the build context).
2. Configure the production environment variables listed above (including HTTPS frontend origin in `CORS_ORIGINS`).
3. Set Healthcheck Path to `/api/v1/health/ready` with initial grace period >= `30s`.
4. Deploy and verify `GET https://<backend-domain>/api/v1/health/ready` returns `200` with `"status": "ready"`.

### Step B: Frontend on Vercel
1. Connect GitHub repository to Vercel with **Root Directory** set to `frontend`.
2. Add `VITE_API_BASE_URL=https://<backend-domain>/api/v1` in Vercel Environment Variables.
3. Build command `npm run build`, output directory `dist` (configured automatically via `frontend/vercel.json`).
4. Verify HTTPS site loads with `"Engine Ready"` badge and zero CORS/console errors.

---

## 4. Production Smoke Tests
1. `GET /api/v1/health/live` → `200 {"status": "alive"}`
2. `GET /api/v1/health/ready` → `200` (`model_loaded: true`, `warmup_completed: true`, SHA-256 verified)
3. Open `/studio`, select sample `#3`, run reconstruction → verify non-empty `reconstructed_base64`, MSE/PSNR/SSIM, and error heatmap.
4. Open `/intelligence-lab` → switch layer to `conv2d_5` → verify real feature maps load.
5. Upload an `.svg` file → verify `415 UNSUPPORTED_MEDIA_TYPE` structured error envelope without stack trace.

---

## 5. Rollback Procedure
- **Frontend (Vercel):** Promote the previous verified deployment from Vercel Dashboard → Deployments → **Promote to Production** (instant atomic rollback).
- **Backend (Railway):** Redeploy the prior commit / image tag from Railway Deployments history and confirm `/api/v1/health/ready` returns `200` before routing traffic.
