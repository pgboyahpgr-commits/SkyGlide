"""Exercise the packaged WebView with simulated native events and plan responses."""
import os
from pathlib import Path
import subprocess
import sys
from playwright.sync_api import sync_playwright, expect

root = Path(__file__).resolve().parents[1]
subprocess.run([sys.executable, "windows/build.py", "--ui"], cwd=root, check=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROME"))
    page = browser.new_page(viewport={"width": 668, "height": 578}, reduced_motion="reduce")
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.set_default_timeout(4000)
    page.add_init_script("""
      window.calls=[];window.prefs='';window.link=false;
      window.answer={command:'open calculator'};
      window.hostBridge=async msg=>{
        const [,op,arg,...rest]=msg.split('|').map(decodeURIComponent)
        calls.push([op,arg,...rest])
        if(op==='speechStatus')return window.packInstalled?'ready':'available'
        if(op==='maintenance'){
          if(arg==='speechPack'){window.packInstalled=true;return {Ready:true}}
          return {Tag:window.updateTag||'',Ready:arg==='stageUpdate'}
        }
        if(op==='personal')return prefs
        if(op==='recordingInputs')return [[0,'Headset'],[1,'USB mic']]
        if(op==='savePersonal')prefs=arg
        if(op==='look')return {id:5,labels:[['Edit',500,350]],title:'Draft'}
        if(op==='account'){
          const q=JSON.parse(arg)
          if(q.Action==='connect')link=true
          if(q.Action==='logout')link=false
          if(q.Action==='ask'){
            window.last=q
            if(window.hold)await new Promise(resolve=>window.finish=resolve)
          }
          return JSON.stringify({Sharing:link,Label:link?'Test account':'',
              Models:[{Slug:'first'},{Slug:'second',display_name:'Example model'}], Answer:JSON.stringify(answer)})
        }
        return true
      }
    """)
    page.goto((root / "dist/Windows/panel.html").as_uri())
    def el(name):
        return page.locator("#" + name)
    def shot(name):
        if "--gallery" in sys.argv:
            page.screenshot(path=root / "website/windows" / (name + ".png"), animations="disabled")
    def act_count():
        return page.evaluate("calls.filter(c=>c[0]==='act').length")
    def submit(text):
        el("command").fill(text)
        el("command").press("Enter")
    expect(el("title")).to_have_text("Welcome to SkyGlide")
    shot("welcome")
    el("next").click()
    expect(el("next")).to_be_disabled()
    shot("account")
    el("login").click()
    el("model").select_option("second")
    el("next").click()
    shot("access")
    el("check").click()
    page.evaluate("signal('check:heard','Hello')")
    expect(el("result")).to_contain_text("Hello")
    assert not page.evaluate("window.last")
    el("next").click()
    shot("shortcut")
    el("next").click()
    expect(el("title")).to_have_text("Stopping SkyGlide")
    shot("stop")
    el("next").click()
    expect(el("title")).to_have_text("SkyGlide is ready")
    shot("ready")
    el("next").click()
    page.set_viewport_size(dict(width=406, height=66))
    expect(el("command")).to_be_visible()
    shot("bar")
    el("mic").click()
    page.evaluate("signal('micReady','')")
    expect(el("command")).to_have_attribute("placeholder","Listening…")
    expect(el("heard")).to_have_text("Listening…")
    expect(el("mic")).to_have_accessible_name("Stop listening")
    page.set_viewport_size(dict(width=326, height=66))
    shot("listening")
    page.evaluate("signal('level','65');signal('partial','Open')")
    expect(el("heard")).to_have_text("Open")
    assert page.evaluate("document.getElementById('level').value===65")
    page.evaluate("signal('heard','Open calculator')")
    page.set_viewport_size(dict(width=406, height=235))
    expect(el("approve")).to_be_visible()
    assert not page.evaluate("window.last")
    assert act_count() == 0
    el("cancel").click()
    submit("Open calculator")
    expect(el("approve")).to_be_visible()
    assert page.evaluate("last.Model==='second' && !JSON.parse(last.Text).labels.length")
    el("approve").click()
    assert act_count() == 1 and page.evaluate("calls.some(c=>c[0]==='act' && c[2]==='open' && c[3]==='calculator')")
    submit("Open calculator")
    expect(el("approve")).to_be_visible()
    page.evaluate("signal('target','Other window')")
    expect(el("approve")).to_be_hidden()
    page.evaluate("window.hold=true")
    submit("Open calculator")
    page.wait_for_function("!!window.finish")
    el("cancel").click()
    page.evaluate("window.hold=false;finish()")
    expect(el("approve")).to_be_hidden()
    page.evaluate("window.answer={command:'type secret'}")
    submit("Explain something")
    expect(el("message")).to_contain_text("Unsupported")
    assert act_count() == 1
    page.set_viewport_size(dict(width=552,height=695))
    el("gear").click()
    expect(el("notice")).to_have_text("Connected to ChatGPT")
    # Capture the complete scrollable sheet, including its footer.
    if "--gallery" in sys.argv:
        height = el("settings").evaluate("s=>s.scrollHeight")
        page.set_viewport_size(dict(width=552, height=height))
        shot("settings")
        page.set_viewport_size(dict(width=552, height=695))
    el("devices").select_option("1:USB mic")
    el("test").click()
    assert page.evaluate("calls.some(c=>c[0]==='mic' && c[1]==='test' && c[3]==='1:USB mic')")
    page.evaluate("signal('check:soundStart','');signal('check:timeout','')")
    expect(el("meter")).to_contain_text("Audio detected")
    el("share").check()
    el("done").click()
    page.evaluate("window.answer={answer:'Done reading'}")
    submit("What can you see?")
    expect(el("message")).to_have_text("Done reading")
    assert page.evaluate("JSON.parse(last.Text).labels[0]==='Edit'")
    page.evaluate("window.answer={kind:'click',label:'Edit'}")
    submit("Click Edit")
    expect(el("approve")).to_be_visible()
    assert page.evaluate("calls.some(c=>c[0]==='mark' && c[2]==='click' && c[6]==='invoke')")
    el("command").fill("New request")
    expect(el("approve")).to_be_hidden()
    assert act_count() == 1
    page.evaluate("window.answer={command:'open calculator',extra:'open camera'}")
    submit("Open Calculator")
    expect(el("message")).to_contain_text("No supported step")
    el("mic").click()
    assert page.evaluate("calls.some(c=>c[0]==='mic' && c[1]==='on' && c[3]==='1:USB mic')")
    page.evaluate("signal('micError','No recording device')")
    expect(el("message")).to_have_text("No recording device")
    el("mic").click()
    page.evaluate("signal('uncertain','Open Calculator')")
    expect(el("command")).to_have_value("Open Calculator")
    expect(el("approve")).to_be_hidden()
    assert act_count() == 1
    el("gear").click()
    el("devices").select_option("")
    el("done").click()
    el("mic").click()
    page.evaluate("signal('routeChanged','')")
    page.evaluate("signal('heard','Draw a line from Start to Stop')")
    expect(el("heard")).to_have_text("Starting microphone…")
    assert page.evaluate("calls.some(c=>c.join('|')==='caption|write|Start|Stop')")
    page.evaluate("signal('heard','Write Thank you on my desktop')")
    expect(el("heard")).to_have_text("Starting microphone…")
    assert page.evaluate("calls.some(c=>c.join('|')==='caption|write|Thank you')")
    page.evaluate("signal('heard','Stop')")
    page.wait_for_timeout(400)
    expect(el("mic")).to_have_accessible_name("Microphone")
    assert act_count()==1
    el("gear").click()
    el("meterOnly").click()
    page.evaluate("signal('check:level','80')")
    assert el("level").evaluate("e=>e.value") == 80
    el("meterOnly").click()
    el("playback").click()
    assert page.evaluate("calls.some(c=>c[0]==='mic' && c[1]==='test' && c[2]==='playback')")
    el("playback").click()
    el("test").click()
    page.evaluate("signal('check:speechUnavailable','Speech engine missing')")
    expect(el("meter")).to_contain_text("Speech engine missing")
    el("repair").click()
    expect(el("engine")).to_have_value("offline")
    el("test").click()
    page.evaluate("signal('check:heard','Open Calculator')")
    expect(el("meter")).to_contain_text("Open Calculator")
    assert act_count()==1
    page.evaluate("window.updateTag='v0.12.0-rc.16'")
    el("stage").check()
    el("checkUpdate").click()
    expect(el("folder")).to_be_visible()
    expect(el("updateState")).to_contain_text("checksum verified")
    el("logout").click()
    expect(el("next")).to_be_disabled()
    assert not errors, errors
    browser.close()
    print("PASS onboarding, microphone events, model, approve, cancel, stale reply, labels, logout")
