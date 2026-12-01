"""Full-stack Playwright E2E browser verification (run with RUN_E2E=1)."""

import os
import subprocess
import sys
import time
from pathlib import Path

import httpx
import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
FRONTEND_DIR = PROJECT_ROOT / "frontend"


def _wait_for_url(url: str, timeout: float = 45.0) -> None:
    deadline = time.monotonic() + timeout
    last_exc: Exception | None = None
    while time.monotonic() < deadline:
        try:
            r = httpx.get(url, timeout=2.0)
            if r.status_code == 200:
                return
        except httpx.HTTPError as exc:
            last_exc = exc
        time.sleep(0.5)
    raise TimeoutError(f"Timed out waiting for {url}") from last_exc


@pytest.mark.skipif(os.getenv("RUN_E2E") != "1", reason="Set RUN_E2E=1 to execute live browser E2E suite.")
def test_end_to_end_user_workflows_and_responsive_viewports(tmp_path: Path):
    from playwright.sync_api import sync_playwright

    backend_proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000"],
        cwd=str(BACKEND_DIR),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    frontend_proc = subprocess.Popen(
        ["npm.cmd" if os.name == "nt" else "npm", "run", "dev", "--", "--host", "127.0.0.1", "--port", "5173"],
        cwd=str(FRONTEND_DIR),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    try:
        _wait_for_url("http://127.0.0.1:8000/api/v1/health/ready", timeout=60.0)
        _wait_for_url("http://127.0.0.1:5173/", timeout=30.0)

        bad_svg = tmp_path / "invalid.svg"
        bad_svg.write_text("<svg xmlns='http://www.w3.org/2000/svg'></svg>", encoding="utf-8")

        console_errors: list[str] = []
        with sync_playwright() as p:
            browser = p.chromium.launch()
            context = browser.new_context(viewport={"width": 1440, "height": 900}, accept_downloads=True)
            page = context.new_page()
            page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)

            # 1. Homepage & readiness
            page.goto("http://127.0.0.1:5173/", wait_until="networkidle")
            page.get_by_text("Engine Ready").wait_for(timeout=10000)

            # 2. Sample -> Noise -> Reconstruct -> Evaluation
            page.get_by_role("option", name="MNIST test digit 5 #5").click()
            page.get_by_role("button", name="Run AI Reconstruction").click()
            page.get_by_role("slider", name="Before and after reconstruction comparison slider").wait_for(timeout=15000)
            page.get_by_text("Quality vs. Clean Ground Truth").wait_for(timeout=5000)

            # 3. Draw digit -> Reconstruct -> Download
            page.get_by_role("tab", name="Draw Digit").click()
            page.get_by_text("Blank canvas").wait_for()
            canvas = page.get_by_label("Handwritten digit drawing canvas")
            box = canvas.bounding_box()
            assert box is not None
            page.mouse.move(box["x"] + 110, box["y"] + 50)
            page.mouse.down()
            page.mouse.move(box["x"] + 110, box["y"] + 170)
            page.mouse.up()
            page.get_by_text("Ink detected").wait_for(timeout=5000)
            page.get_by_role("button", name="Run AI Reconstruction").click()
            page.get_by_text("Quality vs. Clean Ground Truth").wait_for(timeout=15000)
            with page.expect_download() as dl_info:
                page.get_by_role("button", name="PNG", exact=True).click()
            assert dl_info.value.suggested_filename.endswith(".png")

            # 4. Upload invalid SVG file -> safe validation error
            page.get_by_role("tab", name="Upload PNG/JPG").click()
            page.locator('input[type="file"]').set_input_files(str(bad_svg))
            page.get_by_text("Only PNG and JPEG images are accepted").wait_for(timeout=5000)

            # 5. Intelligence Lab layer selection & Benchmarks
            page.get_by_role("link", name="What Happens in a Conversation").click()
            page.get_by_text("Showing 8 of 8 channels from max_pooling2d_3").wait_for(timeout=15000)
            page.get_by_role("option", name="#1 encoder conv2d_5").click()
            page.get_by_text("from conv2d_5").wait_for(timeout=15000)

            page.get_by_role("link", name="Model Performance").click()
            page.get_by_text("0.004247").wait_for(timeout=10000)

            # 6. Tablet (768x1024) & Mobile (390x844) overflow checks
            for vp in ({"width": 768, "height": 1024}, {"width": 390, "height": 844}):
                page.set_viewport_size(vp)
                for route in ("/", "/intelligence-lab", "/benchmarks"):
                    page.goto(f"http://127.0.0.1:5173{route}", wait_until="networkidle")
                    overflow = page.evaluate("document.documentElement.scrollWidth > window.innerWidth")
                    assert overflow is False, f"Horizontal overflow on {route} at {vp}"

            assert console_errors == [], f"Console errors encountered: {console_errors}"
            browser.close()
    finally:
        backend_proc.terminate()
        frontend_proc.terminate()
        backend_proc.wait(timeout=10)
        frontend_proc.wait(timeout=10)
