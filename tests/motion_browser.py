"""Test the real landing route, not a mock, with desktop and narrow browsers."""
import functools
import http.server
import os
from pathlib import Path
from tempfile import gettempdir
import threading
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
SHOTS=Path(os.environ.get("SKYGLIDE_SCREENSHOTS", gettempdir()))
PINNED="https://github.com/sivasaiboggu/SkyGlide/releases/download/v0.12.0-windows-rc.5/SkyGlide-Setup-x64-unsigned.exe"


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


def check(browser,url,width):
    page=browser.new_page(viewport={"width":width,"height":1000 if width>800 else 860},reduced_motion="no-preference")
    errors, off_origin=[], []
    page.on("pageerror",lambda err:errors.append(str(err)))
    page.on("request",lambda request: off_origin.append(request.url) if not request.url.startswith(url) else None)
    page.goto(url)
    root=page.locator("html")
    frame=page.locator(".console")
    toggle=page.locator("#motion-toggle")
    assert toggle.get_attribute("aria-pressed")=="true"
    assert page.evaluate("document.documentElement.scrollWidth===innerWidth")
    assert page.locator('a[href$=".exe"]').evaluate_all("links=>links.map(link=>link.href)")==[PINNED]*3
    page.locator("#feature-review").scroll_into_view_if_needed()
    page.locator("#feature-review").wait_for()
    page.wait_for_function("document.querySelector('#feature-review').hasAttribute('data-motion-playing')")
    assert page.locator("#feature-review .mini-review").evaluate("el=>getComputedStyle(el).animationName")=="lay-down-review"
    page.locator("#feature-review a").focus()
    page.keyboard.press("Enter")
    assert page.url.endswith("#demo")
    assert frame.get_attribute("data-scene")=="review"
    assert frame.get_attribute("data-phase")=="ready"
    assert frame.get_attribute("data-handoff")=="1"
    page.wait_for_function('document.querySelector("[data-mode=review]") === document.activeElement')
    page.locator("#play").click()
    assert frame.get_attribute("data-phase")=="awaiting"
    page.wait_for_timeout(1050)
    assert frame.get_attribute("data-phase")=="awaiting"
    page.locator("#cancel").focus()
    page.keyboard.press("Enter")
    assert frame.get_attribute("data-phase")=="cancelled"
    assert page.locator("#example-detail").get_attribute("href")=="#feature-review"
    page.locator("#example-detail").click()
    assert page.url.endswith("#feature-review")
    page.locator('[data-mode="find"]').click()
    page.locator("#play").click()
    page.wait_for_function("document.querySelector('.console').dataset.phase === 'done'")
    page.evaluate("scrollTo(0,0)")
    page.screenshot(path=str(SHOTS/f"sky-motion-{width}.png"),animations="disabled")
    if width>800:
        page.locator("#features").scroll_into_view_if_needed()
        page.screenshot(path=str(SHOTS/"sky-motion-feature-desktop.png"),animations="disabled")
    toggle.click()
    assert root.get_attribute("data-motion")=="off"
    assert page.locator(".sample-win").evaluate("el=>getComputedStyle(el).transitionDuration")=="0s"
    page.locator('[data-mode="arrange"]').click()
    page.locator("#play").click()
    assert frame.get_attribute("data-phase")=="done"
    toggle.click()
    assert root.get_attribute("data-motion")=="on"
    page.emulate_media(reduced_motion="reduce")
    page.wait_for_function("document.querySelector('#motion-toggle').disabled && document.documentElement.dataset.motion === 'off'")
    assert not errors and not off_origin,(errors,off_origin)
    page.close()
    print(f"PASS {width}px: finite card animation, bidirectional handoff, manual approval, motion toggle, device setting and pinned EXE links",flush=True)


with http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Handler,directory=str(ROOT))) as server:
    threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"),args=["--disable-dev-shm-usage"])
            for w in (1440,390,320):
                check(browser,f"http://127.0.0.1:{server.server_port}",w)
            browser.close()
    finally:
        server.shutdown()
