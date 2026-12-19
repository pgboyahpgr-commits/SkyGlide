"""Prove the page remains styled when the previous external stylesheets are unavailable."""
import argparse
import functools
import http.server
import os
from pathlib import Path
from tempfile import gettempdir
from threading import Thread
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get("SKYGLIDE_SCREENSHOTS", gettempdir()))
OLD = ("site.css", "workbench.a7329725.css", "motion.css", "operator-desk.70259cee.css")
WIDTHS = (360, 390, 430, 768, 1024, 1440, 1920)
DIRECT = "https://github.com/sivasaiboggu/SkyGlide/releases/download/v0.12.0-windows-rc.5/SkyGlide-Setup-x64-unsigned.exe"


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def serve(directory):
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(directory)))
    Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_port}"


def measure(page):
    return page.evaluate("""()=>{
      const ink=selector=>getComputedStyle(document.querySelector(selector));
      return {
       margin:ink('body').margin, tray:ink('.demo-body').display,
       hero:ink('.hero').display,font:ink('body').fontFamily,
       radio:ink('#status-options input').opacity,
       statusGrid:ink('.status-options').display,
       stageAsset:ink('.stage').backgroundImage.startsWith('url(') ? new URL(ink('.stage').backgroundImage.slice(5,-2)).pathname : null,
       overflow:document.documentElement.scrollWidth>innerWidth
      };
    }""")


def open_page(browser, width, url, blockers=()):
    page = browser.new_page(viewport={"width":width, "height":900}, reduced_motion="reduce")
    blocked = []
    if blockers:
        def decide(route):
            path = urlsplit(route.request.url).path.split("/")[-1]
            if path in blockers:
                blocked.append(path)
                route.abort()
            else:
                route.continue_()
        page.route("**/*", decide)
    page.goto(url)
    page.locator("#status-guide summary").click()
    return page, blocked


def proof(browser, legacy, patched):
    old, _ = open_page(browser, 390, legacy)
    good = measure(old)
    assert good["tray"] == "grid" and good["margin"] == "0px"
    old.close()

    old, blocked = open_page(browser, 390, legacy, ("site.css",))
    absent_base = measure(old)
    assert blocked == ["site.css"], blocked
    assert absent_base["tray"] == "block" and absent_base["margin"] == "8px", absent_base
    old.locator(".console").screenshot(path=str(OUT/"sky-atomic-legacy-missing-base-390.png"))
    old.close()

    old, blocked = open_page(browser, 390, legacy, ("workbench.a7329725.css",))
    absent_workbench = measure(old)
    assert blocked == ["workbench.a7329725.css"], blocked
    assert absent_workbench["radio"] == "1" and absent_workbench["statusGrid"] == "block", absent_workbench
    old.locator("#status-guide").screenshot(path=str(OUT/"sky-atomic-legacy-missing-workbench-390.png"))
    old.close()

    repaired, blocked = open_page(browser, 390, patched, OLD)
    result = measure(repaired)
    assert not blocked, blocked
    assert result == good,(good,result)
    repaired.locator(".console").screenshot(path=str(OUT/"sky-atomic-repaired-390.png"))
    repaired.locator("#status-guide").screenshot(path=str(OUT/"sky-atomic-status-390.png"))
    repaired.close()
    print(f"390px: legacy site.css loss made the desk {absent_base['tray']} with {absent_base['margin']} body margin; "
          f"legacy workbench loss made the radios opacity {absent_workbench['radio']}. "
          "Inline candidate exactly equals unblocked layout, with no stylesheet request.", flush=True)


def check(browser, legacy, patched, width):
    baseline, _ = open_page(browser, width, legacy)
    expected = measure(baseline)
    baseline.close()
    page, blocked = open_page(browser, width, patched, OLD)
    assert not blocked and not measure(page)["overflow"] and measure(page) == expected,(width,blocked,expected,measure(page))
    assert page.locator('a[href$=".exe"]').evaluate_all("links=>links.map(link=>link.href)")==[DIRECT]*3
    assert page.locator("#motion-toggle").is_disabled()
    assert page.locator("video").get_attribute("autoplay") is None
    page.locator('#status-guide input[value="ready"]').focus()
    page.keyboard.press("ArrowRight")
    assert page.locator('[data-status-example="working"]').is_visible()
    page.locator('[data-mode="find"]').focus()
    page.keyboard.press("Enter")
    page.locator("#play").focus()
    page.keyboard.press("Enter")
    assert page.locator(".console").get_attribute("data-phase")=="done"
    page.locator('[data-mode="review"]').click()
    page.locator("#play").click()
    assert page.locator(".console").get_attribute("data-phase")=="awaiting"
    assert page.locator("#cancel").evaluate("button=>button===document.activeElement")
    page.keyboard.press("Escape")
    assert page.locator(".console").get_attribute("data-phase")=="cancelled"
    assert page.locator("#play").evaluate("button=>button===document.activeElement")
    page.close()
    print(f"PASS {width}px: equal layout even with all old CSS blocked, keyboard status, sample and review",flush=True)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--legacy",type=Path,required=True)
    args=parser.parse_args()
    legacy,legacy_url=serve(args.legacy.resolve())
    repaired,repaired_url=serve(ROOT)
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"),args=["--disable-dev-shm-usage"])
            proof(browser,legacy_url,repaired_url)
            for width in WIDTHS:
                check(browser,legacy_url,repaired_url,width)
            browser.close()
    finally:
        legacy.shutdown()
        repaired.shutdown()
