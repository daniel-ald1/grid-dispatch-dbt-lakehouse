import os
import socket
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

from playwright.sync_api import expect, sync_playwright


def test_dispatch_replay():
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    with subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", "app.py",
         "--server.headless=true", "--server.address=127.0.0.1",
         f"--server.port={port}", "--browser.gatherUsageStats=false"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    ) as server:
        try:
            for _ in range(100):
                if server.poll() is not None:
                    raise RuntimeError("Streamlit exited during startup")
                try:
                    with urlopen(f"{url}/_stcore/health", timeout=1) as response:
                        if response.status == 200:
                            break
                except (URLError, TimeoutError):
                    time.sleep(0.1)
            else:
                raise RuntimeError("Streamlit did not become ready")

            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(
                    executable_path=os.environ.get("CHROMIUM_EXECUTABLE"), headless=True
                )
                page = browser.new_page(viewport={"width": 1440, "height": 1240}, device_scale_factor=1)
                page.goto(url)
                expect(page.get_by_role("heading", name="Grid dispatch replay")).to_be_visible()
                expect(page.get_by_text("8 of 8 checks passed", exact=False)).to_be_visible(timeout=15_000)
                expect(page.get_by_text("Renewable availability", exact=True)).to_be_visible()
                expect(page.locator("canvas").first).to_be_visible()
                screenshot = os.environ.get("GRID_SCREENSHOT")
                if screenshot:
                    Path(screenshot).parent.mkdir(parents=True, exist_ok=True)
                    page.screenshot(path=screenshot, full_page=True, animations="disabled")
                before = page.get_by_test_id("stMetricValue").first.inner_text()
                page.get_by_role("combobox").first.click()
                page.get_by_role("option", name="Coast", exact=True).click()
                expect(page.get_by_test_id("stMetricValue").first).not_to_have_text(before)
        finally:
            server.terminate()
