import functools
import http.server
import os
import re
import socketserver
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(r"C:\Users\NonHi\Desktop\Semester 2\HS001004\khon_kaen_wellness_nursing_home")
QA_DIR = Path(r"C:\Users\NonHi\.gemini\antigravity\brain\1f3a526d-6e66-437d-b4f0-1f5f2817910e\scratch\qa_slides")
QA_DIR.mkdir(parents=True, exist_ok=True)

EMOJI_RE = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]")

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

def main():
    handler = functools.partial(QuietHandler, directory=str(ROOT))
    with socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler) as httpd:
        port = httpd.server_address[1]
        t = threading.Thread(target=httpd.serve_forever, daemon=True)
        t.start()
        url = f"http://127.0.0.1:{port}/aunjai_presentation.html"

        console_errors = []
        page_errors = []
        broken_imgs = []
        emoji_hits = []

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=["--use-gl=angle", "--use-angle=swiftshader"])
            page = browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1.0)
            page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
            page.on("pageerror", lambda err: page_errors.append(str(err)))

            page.goto(url, wait_until="domcontentloaded", timeout=20000)
            page.evaluate("() => document.fonts.ready")
            page.wait_for_timeout(1200)

            # Check images across entire DOM
            imgs = page.evaluate("""() => Array.from(document.querySelectorAll('img')).map(img => ({
                alt: img.alt, src: img.getAttribute('src'), complete: img.complete, w: img.naturalWidth
            }))""")
            for im in imgs:
                if im["src"] and not (im["complete"] and im["w"] > 0):
                    # fallback image on slide 11 might have display:none unless active
                    broken_imgs.append(im)

            # Check emojis in text
            text_all = page.evaluate("() => document.body.innerText")
            emojis = EMOJI_RE.findall(text_all)
            if emojis:
                emoji_hits = list(set(emojis))

            total_slides = page.locator(".slide").count()
            print(f"Slides detected: {total_slides} | Total <img>: {len(imgs)}", flush=True)

            for i in range(total_slides):
                if i > 0:
                    page.keyboard.press("ArrowRight")
                # Let animations / Three.js / odometer settle completely
                wait_ms = 3400 if i == 12 else (2200 if i == 10 else (1200 if i in (0, 1, 2, 11, 13, 14) else 700))
                page.wait_for_timeout(wait_ms)
                fname = QA_DIR / f"slide_{i+1:02d}.png"
                page.screenshot(path=str(fname))
                print(f"Captured {fname.name}", flush=True)

                if i == 9:
                    # Also test Slide 10 site tab switch and capture screenshot
                    page.click('[data-plan-tab="site"]')
                    page.wait_for_timeout(300)
                    page.screenshot(path=str(QA_DIR / "slide_10_site_tab.png"))
                    page.click('[data-plan-tab="floors"]')
                elif i == 10:
                    # Also test Slide 11 cutaway f2 & f1 views & verify canvas render
                    page.click('[data-3d-view="f2"]')
                    page.wait_for_timeout(1400)
                    page.screenshot(path=str(QA_DIR / "slide_11_f2_cutaway.png"))
                    page.click('[data-3d-view="f1"]')
                    page.wait_for_timeout(1500)
                    page.screenshot(path=str(QA_DIR / "slide_11_f1_cutaway.png"))
                    sculta_status = page.text_content("#sculta-mode-label")
                    print(f"Slide 11 3D status after cutaway click: {sculta_status}")
                elif i == 12:
                    # Verify odometer text updated at Year 5
                    odo_val = page.text_content("#odo-base-cf")
                    print(f"Slide 13 odometer readout: {odo_val}")

            browser.close()
        httpd.shutdown()

        print(f"Broken images: {len(broken_imgs)} -> {broken_imgs}")
        print(f"Emoji hits: {len(emoji_hits)} -> {emoji_hits}")
        print(f"Console errors: {len(console_errors)} -> {console_errors}")
        print(f"Page errors: {len(page_errors)} -> {page_errors}")

if __name__ == "__main__":
    main()
