"""
capture_screenshots.py
Captures real high-resolution screenshots of the live Streamlit dashboard pages
using a temporary headless Chrome instance, waiting for Streamlit hydration
(`stStatusWidget` gone + Plotly SVGs rendered) before capturing.
"""
import asyncio
import base64
import json
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

import websockets

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
BASE_URL = "http://localhost:8512"
OUT_DIR = Path("reports/figures")
OUT_DIR.mkdir(parents=True, exist_ok=True)

PAGES = [
    ("screen_01_home.png", "/", None, 0),
    ("screen_02_profile.png", "/profile", None, 0),
    ("screen_02_profile_pros.png", "/profile", None, 580),
    ("screen_03_screener.png", "/screener", None, 0),
    ("screen_04_peers.png", "/peers", None, 0),
    ("screen_06_sectors.png", "/sectors", None, 0),
    ("screen_07_capital.png", "/capital", None, 0),
    ("screen_08_reports.png", "/reports", None, 0),
    ("screen_09_ml.png", "/machine_learning", None, 260),
    ("screen_09_ml_forensics.png", "/machine_learning", "Forensic Earnings Quality", 260),
]

if "--pros-only" in sys.argv:
    PAGES = [("screen_02_profile_pros.png", "/profile", None, 580)]


async def capture_all():
    st_proc = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", "src/dashboard/app.py",
         "--server.port", "8512", "--server.headless", "true", "--browser.gatherUsageStats", "false"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    for _ in range(40):
        try:
            urllib.request.urlopen("http://127.0.0.1:8512", timeout=1)
            break
        except Exception:
            await asyncio.sleep(0.5)
    port = 9229
    tmp_dir = tempfile.mkdtemp(prefix="n100_chrome_")
    proc = subprocess.Popen(
        [
            CHROME_PATH,
            "--headless=new",
            "--disable-gpu",
            f"--remote-debugging-port={port}",
            f"--user-data-dir={tmp_dir}",
            "--window-size=1680,1080",
            "--force-dark-mode",
            "about:blank",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        ws_url = None
        for _ in range(30):
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=2) as r:
                    targets = json.loads(r.read().decode())
                    for t in targets:
                        if t.get("type") == "page":
                            ws_url = t["webSocketDebuggerUrl"]
                            break
                if ws_url:
                    break
            except Exception:
                await asyncio.sleep(0.3)

        if not ws_url:
            raise RuntimeError("Could not connect to temporary headless Chrome CDP.")

        async with websockets.connect(ws_url, max_size=50 * 1024 * 1024) as conn:
            msg_id = 1

            async def cdp(method, params=None):
                nonlocal msg_id
                cid = msg_id
                msg_id += 1
                await conn.send(json.dumps({"id": cid, "method": method, "params": params or {}}))
                while True:
                    raw = await conn.recv()
                    data = json.loads(raw)
                    if data.get("id") == cid:
                        return data.get("result", {})

            await cdp("Emulation.setDeviceMetricsOverride", {
                "width": 1680,
                "height": 1080,
                "deviceScaleFactor": 1.5,
                "mobile": False,
            })
            await cdp("Emulation.setEmulatedMedia", {
                "features": [{"name": "prefers-color-scheme", "value": "dark"}]
            })

            last_route = None
            for fname, route, click_tab, scroll_y in PAGES:
                if route != last_route:
                    url = f"{BASE_URL}{route}"
                    print(f"Navigating to {url} ...")
                    await cdp("Page.navigate", {"url": url})
                    last_route = route
                    # Wait for Streamlit script run to complete (no stStatusWidget and non-empty body)
                    await asyncio.sleep(2.5)
                    for _ in range(35):
                        res = await cdp("Runtime.evaluate", {
                            "expression": """
                            (() => {
                                const running = document.querySelector('[data-testid="stStatusWidget"]');
                                const skeletons = document.querySelectorAll('[data-testid="stSkeleton"]');
                                const app = document.querySelector('[data-testid="stAppViewContainer"]');
                                const textLen = app ? app.innerText.trim().length : 0;
                                return { running: !!running, skeletons: skeletons.length, textLen };
                            })()
                            """,
                            "returnByValue": True,
                        })
                        val = res.get("result", {}).get("value", {})
                        if not val.get("running") and val.get("skeletons", 1) == 0 and val.get("textLen", 0) > 80:
                            break
                        await asyncio.sleep(0.4)
                    await asyncio.sleep(1.5)

                if click_tab:
                    await cdp("Runtime.evaluate", {
                        "expression": f"""
                        (() => {{
                            const tabs = document.querySelectorAll('[data-baseweb="tab"]');
                            for (const t of tabs) {{
                                if (t.innerText.includes({json.dumps(click_tab)})) {{
                                    t.click();
                                    return true;
                                }}
                            }}
                            return false;
                        }})()
                        """
                    })
                    await asyncio.sleep(2.0)

                if scroll_y:
                    await cdp("Runtime.evaluate", {
                        "expression": f"""
                        (() => {{
                            const hs = [...document.querySelectorAll('h2, h3')];
                            const target = hs.find(e => e.innerText.includes('Algorithmic Fundamental Insights'));
                            if (target && {scroll_y} === 580) {{
                                target.scrollIntoView({{behavior: 'instant', block: 'start'}});
                                return;
                            }}
                            const main = document.querySelector('section.main') || document.querySelector('[data-testid="stMain"]');
                            if (main) main.scrollTop = {scroll_y};
                            window.scrollTo(0, {scroll_y});
                        }})()
                        """
                    })
                    await asyncio.sleep(1.0)
                else:
                    await cdp("Runtime.evaluate", {
                        "expression": """
                        (() => {
                            const main = document.querySelector('section.main') || document.querySelector('[data-testid="stMain"]');
                            if (main) main.scrollTop = 0;
                            window.scrollTo(0, 0);
                        })()
                        """
                    })
                    await asyncio.sleep(0.4)

                res = await cdp("Page.captureScreenshot", {"format": "png"})
                img_bytes = base64.b64decode(res["data"])
                out_file = OUT_DIR / fname
                out_file.write_bytes(img_bytes)
                print(f"Saved {out_file} ({len(img_bytes)//1024} KB)")
    finally:
        for p in (proc, st_proc):
            p.terminate()
            try:
                p.wait(timeout=3)
            except Exception:
                p.kill()


if __name__ == "__main__":
    asyncio.run(capture_all())
