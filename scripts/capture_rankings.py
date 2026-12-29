from pathlib import Path
import os
import subprocess
import sys
import time
import urllib.request

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

ROOT = Path(__file__).resolve().parents[1]
URL = "http://127.0.0.1:8732"


def capture():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1200,1100")
    options.add_argument("--force-device-scale-factor=1")
    options.add_argument("--disable-background-networking")
    driver_path = os.environ.get("CHROMEDRIVER")
    service = Service(executable_path=driver_path) if driver_path else Service()
    with webdriver.Chrome(options=options, service=service) as browser:
        browser.get(URL)
        wait = WebDriverWait(browser, 30)
        wait.until(lambda b: b.find_element(By.XPATH, "//button[contains(., 'Run Virtual Screening')]")).click()
        wait.until(lambda b: "Rank #3" in b.find_element(By.TAG_NAME, "body").text)
        ranks = browser.find_elements(By.CSS_SELECTOR, '[data-testid="stAlert"]')
        assert len(ranks) == 3 and all(f"Rank #{i}" in row.text for i, row in enumerate(ranks, 1))
        print([row.text for row in ranks])
        panel = browser.find_element(By.CSS_SELECTOR, '[data-testid="stMainBlockContainer"]')
        # Frame the inputs and rankings, excluding the toolbar and the next section.
        browser.execute_script("""
            const panel = arguments[0];
            const title = panel.querySelector("h1");
            const bottom = arguments[1].getBoundingClientRect().bottom;
            const top = title.getBoundingClientRect().top;
            panel.style.height = (bottom - top + 56) + "px";
            panel.style.paddingTop = "24px";
            panel.style.paddingBottom = "24px";
            panel.style.overflow = "hidden";
            panel.style.boxSizing = "border-box";
            document.querySelector('[data-testid="stHeader"]').style.visibility = "hidden";
        """, panel, ranks[-1])
        time.sleep(0.5)
        output = ROOT / "docs" / "rankings.png"
        output.parent.mkdir(exist_ok=True)
        if not panel.screenshot(str(output)):
            raise RuntimeError("Screenshot failed")


if __name__ == "__main__":
    server = subprocess.Popen([
        sys.executable, "-m", "streamlit", "run", "main_script.py",
        "--server.headless=true", "--server.address=127.0.0.1", "--server.port=8732",
        "--browser.gatherUsageStats=false",
    ], cwd=ROOT)
    try:
        for _ in range(60):
            if server.poll() is not None:
                raise RuntimeError("Streamlit exited")
            try:
                with urllib.request.urlopen(URL + "/_stcore/health", timeout=1):
                    break
            except OSError:
                time.sleep(0.5)
        else:
            raise TimeoutError("Streamlit did not start")
        capture()
    finally:
        server.terminate()
        server.wait()
