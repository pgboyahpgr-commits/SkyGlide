"""Responsive checks for the public demo and the real panel with synthetic host events."""
from pathlib import Path
import os
import subprocess
import sys
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
out = root / "dist" / "interface"
out.mkdir(parents=True, exist_ok=True)
subprocess.run([sys.executable, "windows/build.py", "--ui"], cwd=root, check=True)
errors = []

def check_site(browser, width):
    page = browser.new_page(viewport={"width": width, "height": 840},
                            reduced_motion="no-preference" if width in (390, 1440) else "reduce")
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.goto((root / "website/index.html").as_uri())
    page.evaluate("document.fonts.ready")
    page.screenshot(path=out / f"landing-{width}.png")
    demo = page.locator("#android")
    demo.scroll_into_view_if_needed()
    page.locator('[data-sample="timer"]').click()
    assert "5-minute" in page.inner_text("#phone-result")
    page.locator("#phone-cancel").click()
    assert "Cancelled" in page.inner_text("#phone-result")
    page.locator('[data-sample="camera"]').click()
    assert page.locator("#phone-confirm").is_visible()
    demo.locator(".phone-art > img").evaluate("img=>img.decode()")
    demo.screenshot(path=out / f"phone-{width}.png", animations="disabled")
    assert demo.evaluate("el=>el.scrollWidth <= el.clientWidth+1"), width
    page.locator("#phone-confirm").click()
    assert "Camera would open" in page.inner_text("#phone-result")
    page.locator('[data-sample="math"]').click()
    assert "8.05 km" in page.inner_text("#phone-result")
    assert page.locator("#phone-confirm").is_hidden()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"), width
    page.close()

def check_panel(browser, width):
    page = browser.new_page(viewport={"width": width, "height": 670},
                            reduced_motion="reduce" if width == 360 else "no-preference")
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.add_init_script("""window.calls=[];window.hostBridge=async raw=>{
      const [,op,...args]=raw.split('|').map(decodeURIComponent)
      calls.push([op,...args])
      if(op==='init')return 'Sample document'
      if(op==='personal')return '{}'
      if(op==='config')return {provider:'basic',model:'',flags:'000000'}
      if(op==='look')return {id:10,windowId:'42',title:'Sample document',labels:[]}
      if(op==='microphones')return []
      return true
    }""")
    page.goto((root / "dist/Windows/panel.html").as_uri())
    page.set_default_timeout(6000)
    def fire(name, data=""):
        page.evaluate("args=>signal(...args)", [name, data])
    def snap(label):
        panel = page.locator("#shell")
        panel.screenshot(path=out / f"panel-{width}-{label}.png", animations="disabled")
        assert panel.evaluate("el=>el.scrollWidth<=el.clientWidth+1"), (width, label)
    fire("focus")
    snap("idle")
    page.fill("#text", "18 times 4")
    page.press("#text", "Enter")
    page.locator("#message").filter(has_text="72").wait_for()
    assert page.evaluate("!calls.some(([op])=>['look','act','ask','chat','arm'].includes(op))")
    snap("result")
    page.click("#mic")
    fire("micReady")
    snap("compact")
    fire("focus")
    snap("listening")
    page.click("#stopVoice")
    assert page.get_attribute("#mic","aria-pressed") == "false"
    assert page.evaluate("calls.filter(c=>c[0]==='mic').at(-1)[1]==='off'")
    fire("heard","Open Notepad")
    assert page.evaluate("!calls.some(([op])=>op==='act')")
    snap("stopped")
    page.evaluate("document.getElementById('shell').classList.add('light')")
    snap("light")
    page.fill("#text", "Walk me through zoom in then scroll down")
    page.press("#text", "Enter")
    page.locator("#review").wait_for()
    snap("review")
    page.click("#cancel")
    assert not page.is_visible("#review")
    fire("configured",'{"provider":"local","model":"test","flags":"000000"}')
    fire("focus")
    page.click("#sessionBtn")
    page.locator('summary:text("Talk with a local model")').click()
    page.click("#talkContinuous")
    fire("micReady")
    assert page.get_attribute("#mic","aria-pressed") == "true"
    assert "Ask a question" in page.text_content("#message")
    page.evaluate("() => { const now=performance.now(); performance.now=()=>now+301000 }")
    fire("micReady")
    assert page.get_attribute("#mic","aria-pressed") == "true"
    fire("heard","Stop listening")
    assert page.get_attribute("#mic","aria-pressed") == "false"
    assert page.evaluate("calls.filter(c=>c[0]==='mic').at(-1)[1]==='off'")
    page.close()

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.environ.get("CHROME"), args=["--no-sandbox"])
    for width in (360,390,430,768,1024,1440,1920):
        check_site(browser, width)
    for width in (360,410):
        check_panel(browser, width)
    browser.close()

assert not errors, errors
print("PASS: phone preview, responsive layouts, local calculation, review, continuous Talk and mute")
