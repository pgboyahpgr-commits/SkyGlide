"""Inspect the real spatial guide in Chromium. No native system access."""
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


def verify(browser,url,width):
    page=browser.new_page(viewport={"width":width,"height":900},reduced_motion="no-preference")
    errors, external = [], []
    page.on("pageerror", lambda e:errors.append(str(e)))
    page.on("request",lambda r: external.append(r.url) if not r.url.startswith(url) else None)
    page.goto(url)
    demo=page.locator(".console")
    page.locator('[data-mode="find"]').click()
    results=demo.evaluate('''frame=>{
      frame.querySelector('#play').click();
      const guide=frame.querySelector('.guide');
      const stroke=frame.querySelector('.guide-signal path');
      const target=frame.querySelector('.faux-main em');
      const flight=guide.getAnimations().find(a=>a.effect.getKeyframes().some(k=>k.offsetDistance));
      if (!flight) return null;
      const points=[150,600,1240].map(t=>{
        flight.currentTime=t;
        const box=guide.querySelector('svg').getBoundingClientRect();
        const ring=getComputedStyle(target).outlineColor;
        return [box.left+2,box.top+2,ring,frame.dataset.phase,frame.querySelector('#feedback').textContent];
      });
      flight.finish();
      const t=target.getBoundingClientRect();
      return {
        points,
        target:[t.left,t.top,t.right,t.bottom],
        curve:stroke.getAttribute('d'),
        svg:stroke.ownerSVGElement.getAttribute('viewBox')
      };
    }''')
    assert results and results["curve"].startswith("M") and "C" in results["curve"],results
    p0,p1,p2=results["points"]
    assert all(p[3]=="playing" and "Looking" in p[4] and p[2]=="rgba(0, 0, 0, 0)" for p in (p0,p1,p2)),results
    assert abs(p0[0]-p1[0])>8 and abs(p1[0]-p2[0])>4,results
    left,top,right,bottom=results["target"]
    assert left<=p2[0]<=right and top<=p2[1]<=bottom,results
    page.wait_for_function('document.querySelector(".console").dataset.phase==="done"')
    assert page.locator("#feedback").inner_text().startswith("The orange guide marks Search")
    assert page.locator(".guide-signal").evaluate("el=>getComputedStyle(el).visibility")=="hidden"
    assert page.locator(".faux-main em").evaluate("el=>getComputedStyle(el).outlineColor")!="rgba(0, 0, 0, 0)"
    page.locator(".stage").screenshot(path=str(SHOTS/f"sky-signal-{width}.png"),animations="disabled")
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    assert page.locator('a[href$=".exe"]').evaluate_all("links=>links.map(link=>link.href)")==[DIRECT]*3
    demo.evaluate("frame=>{frame.querySelector('#play').click();frame.querySelector('#reset').click()}")
    page.wait_for_timeout(1460)
    assert demo.get_attribute("data-phase")=="ready"
    page.emulate_media(reduced_motion="reduce")
    page.wait_for_function("document.documentElement.dataset.motion === 'off'")
    page.locator("#play").click()
    assert demo.get_attribute("data-phase")=="done"
    assert demo.get_attribute("data-flight")=="none"
    page.locator('[data-mode="review"]').click()
    page.locator("#play").click()
    assert demo.get_attribute("data-phase")=="awaiting"
    page.locator("#cancel").focus()
    page.keyboard.press("Enter")
    assert demo.get_attribute("data-phase")=="cancelled"
    assert not errors and not external,(errors,external)
    print(f"PASS {width}px: start/mid/end path bounds, no premature claim, result on arrival, reset, reduced motion, review, release links",flush=True)
    page.close()


with http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Handler,directory=str(ROOT))) as server:
    Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"),args=["--disable-dev-shm-usage"])
            for width in (1440,390,320):
                verify(browser,f"http://127.0.0.1:{server.server_port}",width)
            browser.close()
    finally:
        server.shutdown()
