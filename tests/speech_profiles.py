"""Exercise the actual packaged panel with a mocked Windows bridge, no mic or weights."""
import os
import subprocess
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
subprocess.run([sys.executable, 'windows/build.py', '--ui'], cwd=root, check=True)
page = (root/'dist/Windows/panel.html').as_uri()
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.environ.get('CHROME'), args=['--no-sandbox', '--disable-gpu'])
    p = browser.new_page()
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.add_init_script("""window.calls=[]; window.hostBridge=async msg=>{
        const [,op,...args]=msg.split('|').map(decodeURIComponent); calls.push([op,...args]);
        if(op==='config')return {provider:'basic',model:'',flags:'000000'};
        if(op==='init')return 'Notepad';
        if(op==='personal')return location.search?'{"standby":true,"speechInput":"embedded","voiceModel":"small","inputDevice":"usb"}':'{}';
        if(op==='embeddedSpeech')return true;
        if(op==='speechSmallAvailable')return !!window.hasFile;
        if(op==='microphones')return [['usb','USB headset']];
        if(op==='candidate')return null;
        return true;
    }""")

    def js(expr): return p.evaluate(expr)
    def click(id): js(f"document.getElementById('{id}').click()")
    def wait(expr):
        end = time.monotonic() + 5
        while not js(expr):
            if time.monotonic() > end: raise AssertionError(expr)
            p.wait_for_timeout(20)

    p.goto(page)
    wait("calls.some(c=>c[0]==='speechSmallAvailable')")
    click('sessionBtn')
    wait("document.getElementById('voiceModel').value==='base'")
    assert not js("calls.some(c=>['mic','speechModelSource','speechModelFolder'].includes(c[0]))")
    js("document.getElementById('voiceModel').value='small'; document.getElementById('voiceModel').onchange()")
    click('micCheck')
    assert 'Set up' in js("document.getElementById('micPrompt').textContent")
    click('saveVoice')
    assert not js("calls.some(c=>['savePersonal','mic'].includes(c[0]))")
    js("window.hasFile=true"); click('modelRefresh')
    wait("document.getElementById('modelStatus').textContent.startsWith('File found')")
    wait("document.querySelector('#inputDevice option[value=usb]')!==null")
    js("document.getElementById('inputDevice').value='usb'")
    click('micCheck')
    wait("calls.some(c=>JSON.stringify(c)===JSON.stringify(['mic','test','embedded','en','usb','small']))")
    js("signal('check:micError','Invalid optional model')")
    assert 'Invalid optional model' in js("document.getElementById('micPrompt').textContent")
    click('saveVoice')
    wait("calls.some(c=>c[0]==='savePersonal'&&JSON.parse(c[1]).voiceModel==='small')")
    click('sessionBack'); click('mic')
    wait("calls.some(c=>JSON.stringify(c)===JSON.stringify(['mic','on','embedded','en','usb','small']))")
    js("signal('micReady','');signal('uncertain','open pictures');signal('heard','stop listening')")
    wait("calls.filter(c=>c[0]==='mic').at(-1)[1]==='off'")
    assert not js("calls.some(c=>['ask','act','chat','localPlan','speechModelSource','speechModelFolder'].includes(c[0]))")
    p.goto(page+'?removed')
    wait("document.querySelector('#message').textContent.includes('Whisper Small unavailable')")
    assert not js("calls.some(c=>c[0]==='mic')")
    assert not errors, errors
    browser.close()
print('Local speech profiles passed: defaults, missing model, explicit selection, failure, pinned mic, Stop, no fallback or remote action.')
