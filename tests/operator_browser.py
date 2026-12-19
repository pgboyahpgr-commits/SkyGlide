"""Seven-width operator's desk checks using the complete site and real Chromium."""
import functools
import http.server
from pathlib import Path
import os
from tempfile import gettempdir
import threading
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
OUT=Path(os.environ.get("SKYGLIDE_SCREENSHOTS",gettempdir()))
RC5="https://github.com/sivasaiboggu/SkyGlide/releases/download/v0.12.0-windows-rc.5/SkyGlide-Setup-x64-unsigned.exe"
WIDTHS=(360,390,430,768,1024,1440,1920)


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*_args):
        pass


def phase(demo,value):
    demo.page.wait_for_function("(value)=>document.querySelector('.console').dataset.phase===value",arg=value)


def capture(base, page, width):
    page.screenshot(path=str(OUT/f"{base}-{width}.png"),animations="disabled")


def verify_browser(browser,url,width):
    page=browser.new_page(viewport={"width":width,"height":900 if width<700 else 1050},reduced_motion="no-preference")
    errors,external,failed=[],[],[]
    page.on("pageerror",lambda error: errors.append(str(error)))
    page.on("request",lambda request: external.append(request.url) if not request.url.startswith(url) else None)
    page.on("response",lambda response: failed.append(response.url) if response.status>=400 else None)
    page.goto(url)
    demo=page.locator(".console")
    play=page.locator("#play")
    assert page.locator("h1").inner_text()=="Use your voice.\nKeep your mouse."
    assert page.evaluate("document.documentElement.scrollWidth===innerWidth")
    assert page.locator('a[href$=".exe"]').evaluate_all("links=>links.map(a=>a.href)")==[RC5]*3
    assert page.locator(".console").bounding_box()["y"]<660
    phase(demo,"ready")
    capture("sky-operator-ready",page,width)
    page.get_by_role("link",name="Try the demo").click()
    play_bounds=play.bounding_box()
    assert 0<=play_bounds["y"]<page.viewport_size["height"]-play_bounds["height"],(width,play_bounds)
    page.locator('[data-mode="find"]').focus()
    page.keyboard.press("Enter")
    sample=demo.evaluate("""frame=>{
      const play=frame.querySelector('#play'), guide=frame.querySelector('.guide');
      play.click();
      const path=guide.getAnimations().find(a=>a.effect.getKeyframes().some(k=>k.offsetDistance));
      if (!path) return null;
      path.currentTime=475;
      const before=guide.querySelector('svg').getBoundingClientRect();
      play.click();
      const after=guide.querySelector('svg').getBoundingClientRect();
      return {a:[before.x,before.y],b:[after.x,after.y],frozen:path.currentTime,playState:path.playState,
        hidden:getComputedStyle(frame.querySelector('.guide-signal')).visibility};
    }""")
    assert sample and sample["playState"]=="paused" and sample["hidden"]=="visible"
    assert abs(sample["a"][0]-sample["b"][0])<1 and abs(sample["a"][1]-sample["b"][1])<1,sample
    phase(demo,"paused")
    page.wait_for_timeout(250)
    assert abs(page.locator(".guide").evaluate("el=>el.getAnimations().find(a=>a.effect.getKeyframes().some(k=>k.offsetDistance)).currentTime")-sample["frozen"])<2
    if width in (390,1440):
        page.locator(".stage").screenshot(path=str(OUT/f"sky-operator-held-{width}.png"))
    continued=demo.evaluate("""frame=>{
      frame.querySelector('#play').click();
      return frame.querySelector('.guide').getAnimations().find(a=>a.effect.getKeyframes().some(k=>k.offsetDistance)).currentTime;
    }""")
    assert continued>=sample["frozen"]-2,(sample,continued)
    phase(demo,"done")
    if width==1440:
        page.locator("#features").scroll_into_view_if_needed()
        capture("sky-operator-features",page,width)
    # Switching twice while the old path is pending must not re-open a decision or show a stale result.
    demo.evaluate("""frame=>{frame.querySelector('#play').click();frame.querySelector('[data-mode=arrange]').click();
       frame.querySelector('#play').click();frame.querySelector('#reset').click();frame.querySelector('[data-mode=review]').click()}""")
    phase(demo,"ready")
    page.wait_for_timeout(1460)
    phase(demo,"ready")
    assert not page.locator("#review-controls").is_visible()
    play.focus()
    page.keyboard.press("Enter")
    assert page.locator("#cancel").evaluate("el=>el===document.activeElement")
    page.keyboard.press("Escape")
    phase(demo,"cancelled")
    play.focus()
    page.keyboard.press("Enter")
    page.keyboard.press("Tab")
    assert page.locator("#allow").evaluate("el=>el===document.activeElement")
    page.keyboard.press("Enter")
    phase(demo,"done")
    page.locator("#status-guide summary").click()
    for key in ("ArrowRight","ArrowRight","ArrowRight"):
        page.locator("#status-options input:checked").focus()
        page.keyboard.press(key)
    assert page.locator('[data-status-example="review"]').is_visible()
    assert page.evaluate("document.documentElement.scrollWidth===innerWidth")
    assert not errors and not external and not failed,(errors,external,failed)
    print(f"PASS {width}px: layout/manual start, frozen path and resume, rapid reset, keyboard review, status, RC5, zero runtime network/errors",flush=True)
    page.close()


with http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Handler,directory=str(ROOT))) as server:
    threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"),args=["--disable-dev-shm-usage"])
            url=f"http://127.0.0.1:{server.server_port}"
            for w in WIDTHS:
                verify_browser(browser,url,w)
            for width in (360,768,1440):
                page=browser.new_page(viewport={"width":width,"height":900},reduced_motion="reduce")
                page.goto(url); demo=page.locator(".console")
                phase(demo,"ready")
                page.locator("#play").click()
                phase(demo,"done")
                assert demo.get_attribute("data-flight")=="none"
                page.locator('[data-mode=review]').click()
                page.locator("#play").click()
                phase(demo,"awaiting")
                page.close()
            page=browser.new_page(java_script_enabled=False,viewport={"width":360,"height":800})
            page.goto(url); page.locator("#status-guide summary").click()
            assert page.locator('[data-status-example]:visible').count()==6
            assert page.locator('a[href$=".exe"]').first.get_attribute("href")==RC5
            assert page.get_by_role("link",name="Watch the Windows recording instead").is_visible()
            assert not page.locator("#play").is_visible()
            assert page.evaluate("document.documentElement.scrollWidth===innerWidth")
            browser.close()
            print("PASS reduced-motion at 360/768/1440 and no-script 360",flush=True)
    finally:
        server.shutdown()
