# Testing Report — Reconstruct AI

## 1. Test Suites & Verification Results

| Suite | Runner | Scope | Result | Notes |
|---|---|---|---|---|
| Backend Unit & Integration | `pytest tests -v` | Security, Foundation, Preprocessing, Noise, ModelManager, Inference, Activations, Evaluation, APIs, Concurrency | **31 passed**, 0 failed, 1 skipped (`test_e2e_browser.py` requires `RUN_E2E=1`) | Verified against real `Auto_digit_encoder.h5` |
| Backend Lint | `ruff check app tests` | Style, imports, FastAPI defaults, code quality | **Passed** (0 errors) | Clean across `app/` and `tests/` |
| End-to-End Browser Suite | `RUN_E2E=1 pytest tests/test_e2e_browser.py -v` | Real Chromium Playwright against live Uvicorn + Vite | **1 passed** (in 29.26s) | Tested Sample→Reconstruct, Draw→Reconstruct→PNG Download, SVG Rejection, Intelligence Lab layer switch, Benchmarks, and Desktop/Tablet/Mobile viewports (`0` console errors) |
| Frontend Lint | `npm run lint` (`oxlint`) | React hooks, syntax, static checks (35 files) | **Passed** (0 warnings, 0 errors) | Clean |
| Frontend Component Tests | `npm test` (`vitest run`) | Routing, Studio, Upload/Canvas/Noise, Intelligence Lab, Evaluation & Benchmarks | **13 passed**, 0 failed across 4 files | `phase5.test.jsx` (7), `phase6.test.jsx` (3), `phase7.test.jsx` (1), `phase8.test.jsx` (2) |
| Frontend Production Build | `npm run build` (`vite build`) | Route-split production bundle + Tailwind v4 CSS | **Passed** (1.97s) | All JS chunks < 500 kB (`index`: 36.70 kB, `StudioPage`: 42.62 kB, `vendor-charts`: 463.58 kB) |

## 2. E2E Workflows Verified
1. Homepage (`/`) displays live `Engine Ready` status from `/api/v1/health/ready`.
2. Sample selection (`#5`) → Gaussian noise → `/api/v1/reconstruct` → interactive comparison slider + clean-reference MSE/MAE/PSNR/SSIM + residual error heatmap.
3. HTML5 Drawing Canvas blank detection → mouse stroke → `Ink detected` → `/api/v1/reconstruct` → PNG file download verified.
4. Invalid SVG file upload blocked client-side and rejected (`415 UNSUPPORTED_MEDIA_TYPE`) server-side.
5. Intelligence Lab (`/intelligence-lab`) displays 9 verified layers, extracts `max_pooling2d_3` (`7×7×8`) and `conv2d_5` (`28×28×32`) real feature maps.
6. Responsive verification at `1440×900`, `768×1024`, and `390×844` across all 6 routes confirmed zero horizontal overflow and zero console errors.
