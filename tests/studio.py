"""Verify settings UI on a closed test transport without real credentials."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,os
from urllib.parse import unquote
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=os.environ.get('CHROME'),args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':1280,'height':855})
 errors=[];calls=[]
 page.on('pageerror',lambda err:errors.append(err))
 def handler(route):
    req=route.request
    if req.url=='http://127.0.0.1:8675/':
        return route.fulfill(path=root/'ui/studio.html',content_type='text/html; charset=utf-8')
    assert req.url=='http://127.0.0.1:8675/settings'
    assert req.headers['x-glide']=='fixture'
    fields=[unquote(x) for x in req.post_data.split('|')]
    calls.append(fields)
    content={'provider':'basic','model':'','flags':'000000','hasKey':False}
    if fields[0]=='hardware':content=dict(model='qwen2.5vl:3b',state=0,ram=8)
    if fields[0]=='install':content=dict(model='qwen2.5vl:3b',state=2,ram=8)
    if fields[0]=='health':content=dict(dock=True,automation=True,audio=False,voice=True,keys=[True,True,True,False])
    if fields[0]=='test':content="Model found. Vision support was not tested."
    if fields[0]=='save':content={'provider':fields[1],'model':fields[2],'flags':fields[3],'hasKey':fields[1] in ('cloud','gemini')}
    route.fulfill(json=content)
 page.route('**/*',handler)
 page.goto('http://127.0.0.1:8675/#fixture')
 page.wait_for_selector('#link.live',timeout=3000)
 assert page.url.endswith('/'),page.url
 page.wait_for_timeout(350)
 page.screenshot(path=root/'dist/Settings.png',full_page=True)
 page.click('input[value=local]')
 assert page.input_value('#model')=='qwen2.5vl:7b'
 page.click('#test')
 page.get_by_text('Model found.',exact=False).wait_for()
 assert calls[-1][1]=='local'
 page.click('#install')
 page.get_by_text('Download complete.',exact=False).wait_for()
 assert page.input_value('#model')=='qwen2.5vl:3b'
 page.click('input[value=claude]');page.fill('#key','claude-test')
 page.click('input[value=studio]')
 assert page.input_value('#key')=='' and page.is_hidden('#key')
 page.click('input[value=cloud]')
 page.fill('#key','fixture-key')
 page.check('#remember')
 page.click('text=Voice & control')
 page.check('#wake')
 page.click('text=Appearance')
 page.check('#motion')
 page.click('#save')
 page.get_by_text('Saved. Close',exact=False).wait_for()
 assert calls[-1]==['save','cloud','gpt-5-mini','100011','fixture-key','keep']
 assert page.input_value('#key')==''
 page.click('text=Connections')
 page.click('input[value=gemini]')
 assert page.input_value('#key')=='' and 'Gemini' in page.get_attribute('#key','placeholder')
 assert page.is_hidden('#neuralRow') and page.is_hidden('#forget')
 page.fill('#key','different-key')
 page.click('#save')
 page.get_by_text('Saved. Close',exact=False).wait_for()
 assert calls[-1]==['save','gemini','gemini-3.5-flash-lite','100010','different-key','keep']
 page.click('#forget')
 page.wait_for_function("document.getElementById('save').disabled===false")
 assert calls[-1][1]=='basic' and calls[-1][4]==''
 page.click('text=PC check')
 page.wait_for_selector('.check')
 assert page.locator('.check').count()==8 and page.locator('b.missing').count()==2
 assert page.is_hidden('#save') and calls[-1]==['health']
 for width in (360,768,1280):
    page.set_viewport_size({'width':width,'height':780})
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),width
 assert not errors, errors
 browser.close()
 print('PASS settings transport, provider switching, saved credentials, disconnect and responsive layout')
