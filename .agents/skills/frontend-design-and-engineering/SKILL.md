---
name: frontend-design-and-engineering
description: Use when building, designing, styling, or refining any frontend UI, layout, component, or interaction in this project.
---

# Frontend Design & Engineering (Reconstruct AI)

Act as a senior product designer and front-end engineer. Give the website a cohesive visual identity and interactions that fit its purpose, audience, and content—anchored to **Reconstruct AI** (AI Image Restoration & Deep Learning Visualization Studio) and `requirements.md` (when present) as the single source of truth.

## Design & Engineering Process

### 1. Start with the visitor
- Decide what the visitor should **notice first**, **understand next**, and **do after that**.
- Use those priorities to drive layout, typography, color, and motion.
- If the project already defines a brand, components, or design tokens (Tailwind config, CSS variables, or `requirements.md`), start there rather than inventing conflicting styles.

### 2. Choose a visual direction that fits the site
- Match the visual metaphor to the product:
  - A **studio / visualization workspace** should foreground the input canvas/image, restored output, and live neural-network telemetry so key artifacts and metrics are scannable at a glance.
  - Carry that single visual direction consistently across every screen, panel, and state.

### 3. Design the hierarchy before adding polish
- Give each screen **one clear focal point**.
- Use scale, placement, spacing, and contrast to guide attention; group related controls and leave breathing room around primary content.
- Use a restrained palette and give accent colors a consistent functional job (e.g., primary action, restoration highlight, warning/error).
- Display real artifacts (actual noisy inputs, reconstructed outputs, latent feature maps, real model metrics) rather than decorative placeholders.

### 4. Give the experience one signature interaction
- Find the moment that matters most and craft it specifically for this product (for example: an interactive noisy-vs-reconstructed comparison slider/scrub, live noise-injection & instant reconstruction update, or interactive bottleneck layer inspection where labels stay anchored as values animate).
- Use motion purposefully to show **what changed**, **where something went**, or **what is ready next**.
- Keep essential actions usable via **keyboard and touch**, and respect `prefers-reduced-motion`.

### 5. Make every control work
- Implement every visible control—no dead buttons or stubbed toggles.
- Design and handle all relevant UI states:
  - `default`, `selected`, `hover`, `focus-visible`
  - `loading` (inference / upload in progress)
  - `empty` (initial workspace guidance)
  - `success` (reconstruction + metrics ready)
  - `error` (invalid file, backend unreachable, model failure)
- Compose the mobile layout intentionally for smaller screens with readable typography and easy-to-reach controls.
- Keep supporting copy short, technical where helpful, and specific.

### 6. Inspect the rendered website and refine it
- Verify the rendered UI at both **desktop** and **mobile** viewports.
- Squint-test the layout to confirm the intended focal point still wins.
- Walk through the primary task with **keyboard** and **touch** (or responsive viewport simulation).
- Fix weak contrast, awkward spacing, horizontal overflow, clipped elements, and sluggish transitions.
- If the design feels generic, improve **composition, typography, or imagery** first before adding decorative effects.
- Keep all work strictly within the project scope and `requirements.md`.

## Project Brief Context
- **Product:** Reconstruct AI — AI Image Restoration & Deep Learning Visualization Studio
- **Stack:** React + Vite + Tailwind CSS (frontend) connected to Python + FastAPI + TensorFlow/Keras `.h5` backend
- **Rule:** Before implementing frontend features, read `requirements.md`, `implementation_plan.md`, and `AGENTS.md` (if present in the repository) so design decisions align with the established architecture and constraints.
