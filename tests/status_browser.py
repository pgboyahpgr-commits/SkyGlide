"""Verify the status reference is accessible and never runs the simulator."""
import functools
import http.server
import os
from pathlib import Path
from tempfile import gettempdir
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
SHOTS=Path(os.environ.get("SKYGLIDE_SCREENSHOTS",gettempdir()))
PINNED="https://github.com/sivasaiboggu/SkyGlide/releases/download/v0.12.0-windows-rc.5/SkyGlide-Setup-x64-unsigned.exe"
STATES=("ready","working","paused","review","done","cancelled")


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


def check(browser,url,width,reduced):
    page=browser.new_page(viewport={"width":width,"height":900},reduced_motion="reduce" if reduced else "no-preference")
    errors,external=[],[]
    page.on("pageerror",lambda err:errors.append(str(err)))
    page.on("request",lambda r:external.append(r.url) if not r.url.startswith(url) else None)
    page.goto(url)
    guide=page.locator("#status-guide")
    console=page.locator(".console")
    page.locator('[data-mode="review"]').click()
    page.locator("#play").focus()
    page.keyboard.press("Enter")
    assert console.get_attribute("data-phase")=="awaiting"
    assert page.locator("#cancel").evaluate("el=>el===document.activeElement")
    assert guide.get_attribute("open") is None
    summary=guide.locator("summary")
    summary.focus()
    page.keyboard.press("Enter")
    assert guide.get_attribute("open") is not None
    page.keyboard.press("Tab")
    assert guide.locator('input[value="ready"]').evaluate("el=>el===document.activeElement")
    for index,state in enumerate(STATES):
        if index:
            page.keyboard.press("ArrowRight")
        assert guide.locator(f'input[value="{state}"]').is_checked()
        assert guide.locator(f'[data-status-example="{state}"]').is_visible()
        assert guide.locator("[data-status-example]:visible").count()==1
        assert console.get_attribute("data-phase")=="awaiting"
        assert page.evaluate("document.documentElement.scrollWidth===innerWidth")
    page.keyboard.press("Escape")
    assert console.get_attribute("data-phase")=="awaiting"
    guide.get_by_text("Review",exact=True).click()
    assert guide.locator('[data-status-example="review"]').is_visible()
    if not reduced:
        guide.screenshot(path=str(SHOTS/f"sky-status-{width}.png"),animations="disabled")
    assert page.locator('a[href$=".exe"]').evaluate_all("links=>links.map(a=>a.href)")==[PINNED]*3
    assert not errors and not external,(errors,external)
    page.close()
    print(f"PASS {width}px ({'reduced' if reduced else 'normal'}): six keyboard states, review unaffected, no overflow, pinned download",flush=True)


with http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Handler,directory=str(ROOT))) as server:
    Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"),args=["--disable-dev-shm-usage"])
            url=f"http://127.0.0.1:{server.server_port}"
            for width in (1440,390,320):
                for reduced in (False,True):
                    check(browser,url,width,reduced)
            static=browser.new_page(java_script_enabled=False,viewport={"width":320,"height":850})
            static.goto(url)
            static.locator("#status-guide summary").click()
            assert static.locator("#status-guide [data-status-example]:visible").count()==6
            assert not static.locator("#status-options").is_visible()
            print("PASS script-free fallback: all six static descriptions are available",flush=True)
            browser.close()
    finally:
        server.shutdown()
