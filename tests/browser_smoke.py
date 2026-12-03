"""Chromium smoke test for the three actual CSS motion demonstrations."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)
    def log_message(self, *args):
        pass

def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
    errors = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            page.goto(f"http://127.0.0.1:{server.server_port}/demo/index.html", wait_until="load")
            assert page.locator(".card").count() == 3
            assert page.locator("h1").count() == 1
            output = ROOT / "artifacts" / "screenshots"; output.mkdir(parents=True, exist_ok=True)
            for width, height, label in [(1440, 900, "desktop"), (768, 1024, "tablet"), (390, 844, "mobile")]:
                page.set_viewport_size({"width": width, "height": height})
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1"), f"horizontal overflow at {width}px"
                page.screenshot(path=str(output / f"motion-dna-{label}.png"), full_page=True)
            page.emulate_media(reduced_motion="reduce")
            assert page.locator("h1").is_visible()
            assert not errors, errors
            browser.close()
    finally:
        server.shutdown(); server.server_close(); thread.join(timeout=2)
    print("PASS: MotionDNA demo at desktop/tablet/mobile and reduced-motion preference")

if __name__ == "__main__":
    main()
