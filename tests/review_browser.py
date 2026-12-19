"""Check actual SkyGlide review safety, keyboard, and stable hit areas."""
import functools
import http.server
import os
from pathlib import Path
from tempfile import gettempdir
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SHOTS = Path(os.environ.get("SKYGLIDE_SCREENSHOTS", gettempdir()))
DIRECT = "https://github.com/sivasaiboggu/SkyGlide/releases/download/v0.12.0-windows-rc.5/SkyGlide-Setup-x64-unsigned.exe"


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


def same_hit_area(a, b):
    return all(abs(a[key]-b[key]) < 1 for key in ("x","y","width","height"))


def verify(browser, url, width, reduced):
    page = browser.new_page(viewport={"width":width,"height":900},
                            reduced_motion="reduce" if reduced else "no-preference")
    errors, external = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("request", lambda r: external.append(r.url) if not r.url.startswith(url) else None)
    page.goto(url)
    demo = page.locator(".console")
    play = page.locator("#play")
    cancel = page.locator("#cancel")
    allow = page.locator("#allow")
    phase = lambda: demo.get_attribute("data-phase")
    active = lambda el: el.evaluate("node=>node===document.activeElement")
    coords = lambda el: el.bounding_box()
    page.locator('[data-mode="review"]').click()
    play.scroll_into_view_if_needed()
    before = coords(play)
    page.mouse.click(before["x"] + before["width"] - 5, before["y"] + before["height"]/2)
    assert phase() == "awaiting" and same_hit_area(before,coords(cancel)),(width,reduced,before,coords(cancel))
    page.mouse.click(before["x"] + before["width"] - 5, before["y"] + before["height"]/2)
    assert phase() == "cancelled" and active(play)
    page.keyboard.press("Enter")
    assert phase() == "awaiting" and active(cancel)
    assert not page.locator("#play-controls").is_visible()
    assert page.locator("#review-hint").is_visible()
    if not reduced:
        demo.screenshot(path=str(SHOTS/f"sky-review-{width}.png"),animations="disabled")
    page.keyboard.press("Enter")
    assert phase() == "cancelled" and active(play)
    page.keyboard.press("Enter")
    page.keyboard.press("Escape")
    assert phase() == "cancelled" and active(play)
    page.keyboard.press("Enter")
    page.keyboard.press("Tab")
    assert phase() == "awaiting" and active(allow)
    page.keyboard.press("Enter")
    assert phase() == "done" and active(play)
    assert page.evaluate("document.documentElement.scrollWidth===innerWidth")
    assert page.locator('a[href$=".exe"]').evaluate_all("links=>links.map(a=>a.href)")==[DIRECT]*3
    assert not errors and not external,(errors,external)
    page.close()
    print(f"PASS {width}px ({'reduced' if reduced else 'normal'}): same hit area, safe repeated clicks and Enter, Escape, explicit Tab approval",flush=True)


with http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Handler,directory=str(ROOT))) as server:
    Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"),args=["--disable-dev-shm-usage"])
            for width in (1440,390,320):
                for reduced in (False,True):
                    verify(browser,f"http://127.0.0.1:{server.server_port}",width,reduced)
            browser.close()
    finally:
        server.shutdown()
