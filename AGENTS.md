# AGENTS.md — Mandatory Coding Agent Instructions

> **Applies to:** All AI coding agents working in `TASK-AUTOENCODER` (`reconstruct-ai`).

---

## 1. Prime Directive

1. **Read before writing:** Before creating, modifying, refactoring, or deleting any code, read `requirements.md`, `implementation_plan.md`, and `docs/api_contract.md`.
2. **`requirements.md` is the Single Source of Truth (SSOT):** Never introduce unapproved architectural layers, frameworks, unnecessary dependencies, or unsupported AI capabilities. If code conflicts with `requirements.md`, resolve it in favor of `requirements.md` or escalate to the project owner.
3. **Phase-by-phase execution:** Follow `implementation_plan.md` sequentially. Do not mark a phase complete until all mandatory tests and acceptance criteria pass.

---

## 2. Architecture & Layer Rules

### Backend (`backend/app/`)
- **Strict Dependency Flow:**
  `api/v1/endpoints` → `services` → (`processing`, `intelligence`, `evaluation`, `repositories`) → `core`
- **No Framework Leakage:**
  - `processing/`, `intelligence/`, and `evaluation/` must never import `fastapi` or `starlette`.
  - `api/v1/endpoints/` must never import `tensorflow`, `keras`, or `numpy`.
  - Circular dependencies are strictly prohibited.
- **Model Handling:**
  - Load `models/Auto_digit_encoder.h5` **once** per worker at startup via `ModelManager` (`compile=False`), validate shapes + warmup inference, and record checksum. Never modify the `.h5` file or load it inside request handlers.
  - Preprocess inputs to `(1, 28, 28, 1)` `float32` in `[0.0, 1.0]` and clip `relu` predictions strictly to `[0.0, 1.0]`.

### Frontend (`frontend/src/`)
- **Mandatory Skill:** Whenever building, styling, or refining any frontend UI, layout, component, or interaction, you **MUST** read and follow `.agents/skills/frontend-design-and-engineering/SKILL.md`.
- **Strict Separation:**
  - All HTTP requests live in one centralized client inside `src/services/` (no hardcoded backend URLs in components).
  - Feature logic lives in `src/features/<feature-name>/` and `src/hooks/`.
  - Shared UI primitives live in `src/components/`.
  - Clean up temporary object URLs, event listeners, and in-flight requests (`AbortController`).

---

## 3. Truthfulness, Security & Verification Standards

- **No Fabricated Outputs:** Never simulate or hardcode reconstructions, metrics, model layers, or activation maps. Reference-based quality metrics (MSE, MAE, PSNR, SSIM) must only be presented as restoration quality when a valid clean reference image exists.
- **Security Hygiene:** Accept only PNG and JPEG uploads, enforce size/dimension/magic-byte validation in `backend/app/core/security.py`, apply rate & concurrency limits, and never log uploaded image bytes or leak stack traces.
- **Verification Before Completion:** Run and pass all relevant checks after your final edit:
  - Backend: `pytest` (unit + integration tests)
  - Frontend: `npm run lint`, `npm run build`, `npm test` (Vitest), and Playwright E2E + live UI inspection when UI is built.
- **Documentation Sync:** Update `docs/progress.md` and `implementation_plan.md` checkboxes after each verified phase.
