"""Browser contract test. Fakes only OS input, time-independent events and model responses."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import subprocess,sys,shutil,os
root=Path(__file__).resolve().parents[1]
subprocess.run([sys.executable,'windows/build.py','--ui'],cwd=root,check=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get("CHROME"),args=['--no-sandbox'])
 p=b.new_page(viewport={'width':410,'height':640},device_scale_factor=1.5)
 errors=[]
 p.on('pageerror',lambda e:errors.append(e))
 p.add_init_script("""window.calls=[];window.hostBridge=async msg=>{
 const [token,op,...args]=msg.split('|').map(decodeURIComponent);calls.push([op,...args])
 if(op==='init')return 'Untitled — Notepad'
 if(op==='look')return {windowId:'100',id:1,title:'Untitled — Notepad',labels:[['Save',490,90]],image:'fixture'}
 if(op==='ask')return {message:{content:JSON.stringify(calls.filter(x=>x[0]==='ask').length===1?{kind:'click',x:400,y:250,value:'Format'}:{kind:'answer',note:'The menu is open.'})}}
 return true
 }""")
 p.goto((root/'dist/Windows/panel.html').as_uri());p.set_default_timeout(2200)
 def snap(name):
  p.wait_for_timeout(90)
  p.locator('#shell').screenshot(path=str(root/f'dist/{name}.png'))
  assert p.evaluate("document.querySelector('#shell').scrollWidth<=410")
 def cmd(t):
  p.fill('#text',t);p.press('#text','Enter');p.wait_for_timeout(60)
 def count(op):return p.evaluate('op=>calls.filter(x=>x[0]===op).length',op)
 def fire(event,value=''):p.evaluate('a=>signal(...a)',[event,value])
 snap('ready')
 p.click('#guide');cmd('click save');snap('guide');assert count('mark')==1 and not count('act')
 p.click('#assist');cmd('type Hello | café & keyboard');snap('review')
 assert not count('act')
 p.click('#allow');fire('move');p.wait_for_timeout(480);assert not count('act')
 p.click('#mic');fire('micReady');fire('heard','scroll down');fire('heard','glide approve');p.wait_for_timeout(460)
 assert count('act')==1
 cmd('click save');fire('target','Another window');assert p.is_hidden('#review')
 p.click('#prefs');p.select_option('#provider','local');snap('settings');p.click('#save')
 cmd('open the format menu for me');p.click('#allow');p.wait_for_timeout(1450)
 assert count('ask')==2 and count('act')==2 and p.inner_text('#message')=='The menu is open.'
 cmd('point to Save')
 assert count('ask')==2 and p.evaluate("calls.filter(x=>x[0]==='look').at(-1)[1]==='labels'")
 cmd('Show buttons')
 assert p.evaluate("calls.filter(x=>x[0]==='mark').at(-1)[2]==='buttons'")
 cmd('point to button one')
 assert p.inner_text('#message')=='Here’s Save.'
 cmd('Click that')
 assert p.is_visible('#review') and count('ask')==2 and count('act')==2
 p.click('#cancel')
 cmd('Click button one')
 assert p.text_content('#state')=='Paused' and count('ask')==2
 p.click('#collapse');snap('mini');p.click('#expand')
 p.click('#historyBtn');snap('history');p.click('#back')
 p.click('#prefs');p.select_option('#provider','basic');p.click('#save')
 p.click('#hands');fire('micReady')
 fire('heard','Open Pictures, then snap left')
 p.wait_for_timeout(450);assert count('act')==3
 fire('target','Pictures');p.wait_for_timeout(1100)
 assert p.evaluate("calls.filter(x=>x[0]==='act').slice(-2).map(x=>x[3])")==['pictures','snap left']
 fire('heard','Show grid')
 assert p.evaluate("calls.filter(x=>x[0]==='mark').at(-1)[2]==='grid'")
 fire('heard','click number 24')
 assert p.is_visible('#review')
 fire('heard','Glide approve');p.wait_for_timeout(470)
 assert count('act')==4
 fire('heard','cancel');assert p.is_hidden('#review')
 fire('heard','Show desktop');fire('move');p.wait_for_timeout(440)
 assert count('act')==4
 fire('heard','Switch to Atlas');p.wait_for_timeout(480)
 assert count('act')==5
 fire('heard','Show controls');cmd('open pictures')
 assert p.is_visible('#review')
 fire('heard','stop listening');p.wait_for_timeout(450)
 assert count('act')==5 and p.get_attribute('#hands','aria-pressed')=='false'
 assert not errors,errors
 print('PASS: guide, approval, interruption, voice, focus changes, model continuation, history and compact panel')
 b.close()
