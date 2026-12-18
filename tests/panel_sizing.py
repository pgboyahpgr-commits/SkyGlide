"""Reproduce reopening the full WebView from the 44px native Windows bar."""
import os
from pathlib import Path
import subprocess
import sys
import time
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
subprocess.run([sys.executable, "windows/build.py", "--ui"], cwd=root, check=True)

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.environ.get("CHROME"), args=["--no-sandbox"])
    page = browser.new_page(viewport={"width": 410, "height": 352}, device_scale_factor=1.5)
    page.add_init_script("""window.calls=[];window.hostBridge=async message=>{
      const [,op,...args]=message.split('|').map(decodeURIComponent);
      calls.push([op,...args]);
      if(op==='config')return {provider:'basic',flags:'000000',model:''};
      if(op==='init')return 'Example';
      if(op==='personal')return '{}';
      return true;
    };""")
    page.goto((root / "dist/Windows/panel.html").as_uri())

    def eventually(expression):
        until = time.monotonic() + 4
        while time.monotonic() < until:
            value = page.evaluate(expression)
            if value:
                return value
            page.wait_for_timeout(30)
        raise AssertionError((expression, page.evaluate("calls.slice(-12)")))

    eventually("calls.some(([op,compact])=>op==='dock'&&compact==='1')")
    page.set_viewport_size({"width": 186, "height": 44})
    page.evaluate("window.openFrom=calls.length;signal('focus');")
    eventually("calls.slice(openFrom).some(([op,compact])=>op==='dock'&&compact==='0')")
    height = eventually("""calls.slice(openFrom)
      .find(([op,height])=>op==='size'&&Number(height)>150)?.[1]""")
    assert int(height) <= 676

    # Win32 restores full width once it receives a non-compact size request.
    page.set_viewport_size({"width": 410, "height": int(height)})
    eventually("""document.querySelector('#composer').getBoundingClientRect().bottom <= innerHeight""")
    page.locator("#mic").click()
    eventually("calls.some(([op,action,input])=>op==='mic'&&action==='on'&&input==='embedded')")
    assert page.evaluate("!calls.some(([op])=>['act','arm','ask','chat'].includes(op))")

    # On a very short work area the WebView can still scroll; it must ask
    # Win32 for more room without hiding controls behind the clipped header.
    page.set_viewport_size({"width": 410, "height": 110})
    page.evaluate("signal('focus');")
    eventually("""(()=>{const shell=document.querySelector('#shell');
      return shell.clientHeight<innerHeight&&shell.scrollHeight>shell.clientHeight})()""")
    browser.close()

print("PASS: reopen the 44px dock, fit the full composer, activate the mic, and retain small-window scrolling.")
