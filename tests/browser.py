"""Serve the exact buildless page and check interactions. Uses Python Playwright."""
import functools
import http.server
import os
from pathlib import Path
import threading
from tempfile import gettempdir
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SHOTS = Path(os.environ.get("SKYGLIDE_SCREENSHOTS", gettempdir()))


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


def verify(browser, url, width):
    page = browser.new_page(viewport={"width": width, "height": 1100 if width > 800 else 840},
                            reduced_motion="no-preference")
    errors, remotes = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("request", lambda request: remotes.append(request.url) if not request.url.startswith(url) else None)
    page.goto(url)
    frame = page.locator(".console")
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    assert page.locator("a[href$='.exe']").count() == 3
    frame.scroll_into_view_if_needed()
    if width > 800:
        page.wait_for_function("document.querySelector('.console').dataset.phase === 'done'")
        assert frame.get_attribute("data-scene") == "find"
    else:
        page.wait_for_timeout(1150)  # Let first-view IntersectionObserver settle before interacting.
        if frame.get_attribute("data-phase") == "ready":
            page.locator("#play").click()
        page.wait_for_function("document.querySelector('.console').dataset.phase === 'done'")
    guide = page.locator(".guide")
    guide.evaluate("element => Promise.all(element.getAnimations().map(animation => animation.finished.catch(() => null)))")
    dock = page.locator(".bar").bounding_box()
    desktop = page.locator(".stage").bounding_box()
    assert dock["x"] >= desktop["x"] and dock["x"] + dock["width"] <= desktop["x"] + desktop["width"]
    target = page.locator(".faux-main em").bounding_box()
    position = guide.locator("svg").bounding_box()
    assert target["x"] <= position["x"] + 2 <= target["x"] + target["width"], (width, target, position)
    assert target["y"] <= position["y"] + 2 <= target["y"] + target["height"], (width, target, position)
    page.evaluate("scrollTo(0, 0)")
    page.screenshot(path=str(SHOTS / f"sky-workbench-{width}.png"), full_page=True, animations="disabled")
    page.locator("[data-mode='arrange']").focus()
    page.keyboard.press("Enter")
    # Both native click events are dispatched before the timer; driver latency must not
    # turn the second click into replay after a genuine 950 ms completion.
    page.locator("#play").evaluate("button => {button.click(); button.click()}")
    page.wait_for_timeout(1020)
    assert frame.get_attribute("data-phase") == "paused"
    page.locator("#play").click()
    page.wait_for_function("document.querySelector('.console').dataset.phase === 'done'")
    page.locator("[data-mode='review']").click()
    page.locator("#play").click()
    page.wait_for_timeout(1020)
    assert frame.get_attribute("data-phase") == "awaiting"
    page.locator("#cancel").focus()
    page.keyboard.press("Enter")
    assert frame.get_attribute("data-phase") == "cancelled"
    assert page.locator("#play").evaluate("button => button === document.activeElement")
    page.emulate_media(reduced_motion="reduce")
    page.locator("#play").click()
    page.locator("#allow").click()
    assert frame.get_attribute("data-phase") == "done"
    page.locator("#features").get_by_role("link", name="Try finding a control").click()
    assert page.locator("[data-mode='find']").get_attribute("aria-pressed") == "true"
    page.locator("summary").first.click()
    assert page.locator("details").first.get_attribute("open") is not None
    assert page.locator("video").get_attribute("autoplay") is None
    assert not errors and not remotes, (errors, remotes)
    print(f"PASS {width}px: pointer geometry, motion controls, approval and keyboard, routes, no overflow or external requests", flush=True)
    page.close()


with http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(ROOT))) as server:
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"), args=["--disable-dev-shm-usage"])
            for width in (1440, 768, 390, 320):
                verify(browser, f"http://127.0.0.1:{server.server_port}", width)
            reduced = browser.new_page(viewport={"width": 1440, "height": 1080}, reduced_motion="reduce")
            reduced.goto(f"http://127.0.0.1:{server.server_port}")
            reduced.locator(".console").scroll_into_view_if_needed()
            reduced.wait_for_timeout(1050)
            assert reduced.locator(".console").get_attribute("data-phase") == "ready"
            print("PASS reduced-motion first view stays still")
            browser.close()
    finally:
        server.shutdown()
