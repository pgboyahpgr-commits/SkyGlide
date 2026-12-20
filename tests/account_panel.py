"""Exercise first run, local mode and account isolation with a fake Windows bridge."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

panel = Path(__file__).resolve().parents[1] / "dist/Windows/panel.html"
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROME"), args=["--no-sandbox"])
    for width in (360,410):
        page = browser.new_page(viewport={"width":width,"height":680},reduced_motion="reduce")
        page.set_default_timeout(6000)
        page.add_init_script("""window.sent=[]; window.hostBridge=async value=>{
          const [_,op,arg]=value.split('|').map(decodeURIComponent)
          if(op==='config') return {flags:'000000',provider:'basic'}
          if(op==='tour')return 'new'
          if(op==='init')return 'Private title'
          if(op==='account'){
            const data=JSON.parse(arg)
            window.sent.push(data)
            if(data.Action==='status'||data.Action==='logout')return JSON.stringify({Label:''})
            return JSON.stringify({Label:'Example', Sharing: !window.identityOnly, Models:[{Slug:'test',display_name:'Sample model'}],
              Answer:data.Action==='ask'?'Open Camera':''})
          }
          if(['mic','act','watch','chat','ask'].includes(op))window.sent.push(op)
        }""")
        page.goto(panel.as_uri())
        page.wait_for_selector("#arrival")
        if os.getenv("CAPTURE"):
            page.locator("#shell").screenshot(path="/tmp/welcome"+str(width)+".png")
        page.click("#arrivalNext")
        page.click("#arrivalNext")
        assert "Space" in page.inner_text("#flightSample")
        page.click("#useLocal")
        assert not page.evaluate("window.sent")
        page.click("#accountOpen")
        page.evaluate("window.identityOnly=true")
        page.click("#connectPlan")
        page.get_by_text("Plan access is off",exact=False).wait_for()
        assert not page.locator("#listPlan").is_visible()
        assert not page.locator("#planQuestion").is_visible()
        assert page.locator("#logoutPlan").is_visible()
        page.evaluate("document.querySelector('#listPlan').click()")
        assert page.evaluate("window.sent.map(x=>x.Action)") == ["status","connect"]
        page.evaluate("window.identityOnly=false")
        page.click("#renewPlan")
        page.get_by_text("Using ChatGPT plan",exact=True).wait_for()
        assert page.evaluate("window.sent.at(-1).Action") == "renew"
        assert page.locator("#listPlan").is_visible()
        page.click("#logoutPlan")
        page.evaluate("window.sent=[]")
        page.click("#connectPlan")
        page.get_by_text("Using ChatGPT plan",exact=True).wait_for()
        page.click("#listPlan")
        page.fill("#planText","Explain a shortcut")
        page.click("#sendPlan")
        page.get_by_text("Open Camera",exact=True).wait_for()
        assert page.evaluate("window.sent")==[{"Action":"connect"},{"Action":"models"},
            {"Action":"ask","Model":"test","Text":"Explain a shortcut"}]
        page.click("#logoutPlan")
        assert not page.input_value("#planText")
        page.click("#backLocal")
        assert page.locator("#composer").is_visible()
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        page.close()
    browser.close()
print("PASS account pane, local startup, sign out and text-only bridge")
