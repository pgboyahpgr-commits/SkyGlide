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
 if(op==='act'&&args[1]==='open'&&window.earlyTarget)signal('target',window.earlyTarget)
 if(op==='folderTitle')return window.folderTitles?.shift()??window.earlyTarget??'Pictures'
 if(op==='init')return 'Untitled — Notepad'
 if(op==='look')return {windowId:'100',id:1,title:'Untitled — Notepad',labels:[['Save',490,90]],image:window.testImage||'fixture'}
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
 # Command selection must only prepare a draft, never act on click.
 cmd('What can I say?')
 p.fill('#filter','snap');snap('commands')
 p.click('#catalog button:text("Snap right")')
 assert p.input_value('#text')=='Snap right' and count('act')==5
 p.fill('#text','')
 p.evaluate("""const canvas=document.createElement('canvas');canvas.width=640;canvas.height=360
 const ctx=canvas.getContext('2d');ctx.fillStyle='#e9eef5';ctx.fillRect(0,0,640,360)
 ctx.fillStyle='#172838';ctx.font='bold 30px Arial';ctx.fillText('Weekly report',45,75)
 for(let i=0;i<5;i++)ctx.fillRect(45+i*108,300-[84,135,110,176,156][i],62,[84,135,110,176,156][i])
 window.testImage=canvas.toDataURL('image/jpeg').split(',')[1]""")
 fire('configured','{"provider":"cloud","model":"test","flags":"100000","hasKey":true}')
 fire('focus')
 cmd('Explain this chart');snap('consent')
 assert p.is_visible('#share') and count('ask')==2
 p.click('#denyShare')
 assert not p.get_attribute('#snapshot','src') and count('ask')==2
 cmd('Explain this chart');fire('target','Another app')
 assert not p.is_visible('#share') and count('ask')==2
 cmd('Explain this chart');p.click('#shareOnce');p.wait_for_timeout(100)
 assert count('ask')==3 and not p.is_visible('#share')
 assert p.evaluate("calls.filter(x=>x[0]==='ask').at(-1).at(-1)==='1'")
 cmd('Explain this chart');fire('locked')
 assert not p.get_attribute('#snapshot','src') and count('ask')==3
 fire('focus');p.click('#historyBtn')
 assert p.inner_text('#log')=='No requests yet.'
 p.click('#back');p.click('#hands');fire('micReady')
 fire('heard','snap right');p.wait_for_timeout(220)
 assert count('act')==5
 fire('heard','Hey Glide, snap right');p.wait_for_timeout(330)
 assert count('act')==6
 # Stop during a launch must invalidate the entire chain, even in wake mode.
 fire('heard','Hey Glide, open Pictures then snap left')
 p.locator('#state').get_by_text('Next step',exact=True).wait_for(state='attached')
 fire('heard','Hey Glide, cancel');fire('target','Pictures')
 p.wait_for_timeout(260)
 assert count('act')==7 and p.text_content('#state')=='Stopped'
 # The launch event may precede the host promise and repeat a title.
 p.evaluate("window.earlyTarget='Pictures'; window.folderTitles=['','File Explorer','Pictures - File Explorer']")
 fire('heard','Hey Glide, open Pictures then snap left')
 p.locator('#state').get_by_text('Listening',exact=True).wait_for(state='attached');assert count('act')==9
 assert p.evaluate("calls.filter(x=>x[0]==='act').at(-1)[3]")== 'snap left'
 assert p.evaluate('window.folderTitles.length')==0
 p.evaluate("window.earlyTarget='Inbox';window.folderTitles=[false]")
 fire('heard','Hey Glide, open Pictures then snap right')
 p.locator('#state').get_by_text('Paused',exact=True).wait_for(state='attached')
 assert count('act')==10 and 'verify the folder' in p.text_content('#message')
 fire('heard','Hey Glide, stop listening')
 assert p.get_attribute('#hands','aria-pressed')=='false'
 fire('configured','{"provider":"basic","model":"","flags":"000010","hasKey":false}')
 meters=count('meter')
 fire('level','70')
 assert count('meter')==meters and p.locator('#shell.reduce').count()==1
 assert not errors,errors
 print('PASS: guide, approval, interruption, voice, focus changes, model continuation, history and compact panel')
 b.close()
