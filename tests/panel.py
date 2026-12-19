"""Browser contract test. Fakes only OS input, time-independent events and model responses."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import subprocess,sys,shutil,os,time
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
 if(op==='stop'&&window.holdPlanStop){window.holdPlanStop=false;await new Promise(r=>window.releasePlanStop=r)}
 if(op==='placed')return window.placements?.shift()??true
 if(op==='folderTitle')return window.folderTitles?.shift()??window.earlyTarget??'Pictures'
 if(op==='downloads')return ['notes.pdf','<b>photo</b>.png','unknown.exe']
 if(op==='lowestPrice'){
  if(window.holdPrice)await new Promise(resolve=>window.releasePrice=resolve)
  if(window.mixedPrice)throw Error('The labeled prices use different currencies. Nothing marked.')
  return 3
 }
 if(op==='pointed')return 'Save'
 if(op==='notepadReview'){
  if(window.noNotepad)throw Error('Focus the editable Notepad document with no text selected.')
  if(window.waitNotepad)await new Promise(resolve=>window.resumeNotepad=resolve)
  return {id:61}
 }
 if(op==='notepadWrite'){
  if(window.changedEditor)throw Error('Could not confirm insertion. Check Notepad before trying again.')
  return true
 }
 if(op==='planMove')return {id:44,title:'Atlas'}
 if(op==='moveWindow')return 'waiting'
 if(op==='verifyMove')return 'verified'
 if(op==='chat'&&window.converse){
 const first=JSON.stringify({message:{content:'Try this. '},done:false})+'\\n'
 signal('chatChunk',args[3]+'|'+first)
 if(window.holdTalk)await new Promise(resolve=>window.resumeTalk=resolve)
 return first+JSON.stringify({message:{content:'Open Chrome.'},done:true})+'\\n'
 }
 if(op==='chat'){
 const chunk=t=>'data: '+JSON.stringify({choices:[{delta:{content:t}}]})+'\\n\\n'
 const first=chunk('Open')
 signal('chatChunk',args[3]+'|'+first)
 if(window.hold)await new Promise(resolve=>window.resumeChat=resolve)
 signal('chatChunk',args[3]+'|'+chunk(' Chrome'))
 return first+chunk(' Chrome')+'data: [DONE]\\n\\n'
 }
 if(op==='candidate')return {id:'100',title:'Untitled — Notepad'}
 if(op==='phones')return [['007','Demo phone']]
 if(op==='sendReply')return 'received'
 if(op==='reviewMove')return window.badNonce?'deny':args[1]
 if(op==='receiveDraft')return 'Snap left'
 if(op==='personal'&&location.hash.startsWith('#standby'))return JSON.stringify({standby:true,
     speechInput:location.hash==='#standbyWindows'?'windows':'embedded',
     wake:location.hash==='#standbyCustom'?'Hey Pilot':''})
 if(op==='config'&&location.hash.startsWith('#standby'))return {provider:'basic',model:'',flags:'000000'}
 if(op==='embeddedSpeech'&&location.hash==='#standbyUnavailable')return false
 if(op==='personal'&&location.hash==='#launch')return JSON.stringify({launchMic:true})
 if(op==='config'&&location.hash==='#launch')return {provider:'basic',model:'',flags:'000000'}
 if(op==='microphones')return [['builtin','Laptop microphone'],['headset','USB headset']]
 if(op==='personal'&&location.hash==='#pinned')return JSON.stringify({speechInput:'embedded',inputDevice:'lost'})
 if(op==='init')return 'Untitled — Notepad'
 if(op==='look')return {pointer:{x:332,y:441},windowId:window.foregroundId||'100',id:1,title:'Untitled — Notepad',labels:[['Save',490,90]],image:window.testImage||'fixture'}
 if(op==='ask'&&window.holdInk)await new Promise(resolve=>window.releaseInk=resolve)
 if(op==='ask'&&window.inkResponse)return {message:{content:JSON.stringify(window.inkResponse)}}
 if(op==='ask'&&window.liveFixture)return {message:{content:JSON.stringify({kind:'click',x:200,y:120,value:'Home'})}}
 if(op==='ask')return {message:{content:JSON.stringify(calls.filter(x=>x[0]==='ask').length===1?{kind:'click',x:400,y:250,value:'Format'}:{kind:'answer',note:'The menu is open.'})}}
 return true
 }""")
 p.goto((root/'dist/Windows/panel.html').as_uri());p.set_default_timeout(2200)
 # Poll using DevTools evaluations. Older stock Chromium cannot execute
 # Playwright's injected eval loop under the production panel's strict CSP.
 def eventually(expression,arg=None):
  until=time.monotonic()+6
  while not p.evaluate(expression,arg):
   if time.monotonic()>=until:
    raise AssertionError(f'{expression}: {p.text_content("#state")} / {p.text_content("#message")}')
   p.wait_for_timeout(35)
 def snap(name):
  p.wait_for_timeout(90)
  p.locator('#shell').screenshot(path=str(root/f'dist/{name}.png'))
  assert p.evaluate("document.querySelector('#shell').scrollWidth<=410")
 def cmd(t):
  p.fill('#text',t);p.press('#text','Enter');p.wait_for_timeout(60)
 def count(op):return p.evaluate('op=>calls.filter(x=>x[0]===op).length',op)
 def fire(event,value=''):p.evaluate('a=>signal(...a)',[event,value])
 # Read-only guide bypasses cloud providers and never arms, moves, or clicks.
 baseline={op:count(op) for op in ['arm','act','chat','ask','look','ink','say']}
 cmd("Mark down the lowest price")
 eventually("document.getElementById('message').textContent==='Lowest of 3 labels marked.'")
 p.evaluate("window.mixedPrice=true");cmd("Highlight the cheapest price")
 eventually("document.getElementById('message').textContent.includes('different currencies')")
 p.evaluate("window.mixedPrice=false;window.holdPrice=true");cmd("Mark the lowest price")
 eventually("!!window.releasePrice");fire("endSession");p.evaluate("window.releasePrice()")
 eventually("document.getElementById('state').textContent==='Stopped'")
 assert baseline=={op:count(op) for op in baseline} and count('lowestPrice')==3
 p.evaluate("window.holdPrice=false")
 snap('ready')
 p.click('#sessionBtn');p.click('#micCheck');fire('check:micReady')
 assert 'Open Pictures' in p.inner_text('#micPrompt')
 fire('check:soundStart');fire('check:level','73');fire('check:partial','open')
 fire('check:soundEnd');fire('check:heard','open pictures.')
 fire('check:uncertain','snap right');fire('check:heard','show grid')
 assert '2 of 3' in p.inner_text('#micScore') and 'sound end to final' in p.inner_text('#timings')
 assert 'Some test phrases matched' in p.inner_text('#micPrompt')
 assert p.evaluate("calls.filter(c=>c[0]==='mic').at(-1)[1]==='off'")
 p.click('#micCheck');fire('check:heard','stop listening')
 fire('check:heard','open Chrome')
 assert p.is_hidden('#micLevel') and not count('act') and not count('mark') and not count('look')
 p.click('#sessionBack')
 assert not p.locator('#guide,#assist,#hands').count()
 cmd('point to save');snap('guide');assert count('mark')==1 and not count('act')
 cmd('type Hello | café & keyboard');snap('review')
 assert not count('act')
 p.click('#allow');fire('move');p.wait_for_timeout(480);assert not count('act')
 p.click('#mic');fire('micReady')
 assert p.evaluate("calls.filter(c=>c[0]==='mic').at(-1).slice(1)")==['on','embedded','en']
 fire('partial','troops');fire('unclear')
 assert p.is_visible('#mini') and not p.text_content('#heard') and not count('act')
 fire('draft','Open Pictures');fire('unclear')
 assert p.is_visible('#mini') and not count('act') and not count('ask')
 fire('heard','scroll down');p.wait_for_timeout(460)
 fire('focus')
 assert count('act')==1
 cmd('click save');fire('target','Another window');assert p.is_hidden('#review')
 p.click('#prefs');p.select_option('#provider','local');snap('settings');p.click('#save')
 p.evaluate("const local=document.createElement('canvas');window.testImage=local.toDataURL('image/jpeg').split(',')[1]")
 cmd('open the format menu for me')
 assert count('ask')==0
 p.click('#shareOnce');p.click('#allow');p.click('#shareOnce');p.wait_for_timeout(120)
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
 p.click('#mic');fire('micReady')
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
 # Deliver takeover while arm is pending, without a second browser round trip.
 p.evaluate("()=>{signal('heard','Show desktop');signal('move','')}")
 p.wait_for_timeout(440)
 assert count('act')==4
 fire('heard','Switch to Atlas');p.wait_for_timeout(480)
 assert count('act')==5
 fire('heard','Show controls');cmd('open pictures')
 assert p.is_visible('#review')
 fire('heard','stop listening');p.wait_for_timeout(450)
 assert count('act')==5 and p.get_attribute('#mic','aria-pressed')=='false'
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
 cmd('Explain this chart')
 original=p.get_attribute('#snapshot','src')
 def mask_title():
  box=p.locator('#snapshot').bounding_box()
  def point(x,y):p.mouse.move(box['x']+box['width']*x,box['y']+box['height']*y)
  point(.45,.28);p.mouse.down();point(.03,.07)
  assert p.is_disabled('#shareOnce')
  p.mouse.up()
  p.locator('#shareOnce:enabled').wait_for()
  assert p.get_attribute('#snapshot','src')!=original
 mask_title()
 p.click('#undoMask')
 p.locator('#shareOnce:enabled').wait_for()
 assert p.get_attribute('#snapshot','src')==original
 mask_title();snap('masked')
 preview=p.get_attribute('#snapshot','src')
 p.click('#shareOnce');p.wait_for_timeout(100)
 assert p.evaluate("""async expected=>{
 const body=JSON.parse(calls.filter(x=>x[0]==='ask').at(-1)[3])
 const url=body.messages[1].content[1].image_url.url
 if(url!==expected||!body.messages[0].content.includes('Guide only.'))return false
 const img=new Image();img.src=url;await img.decode()
 const canvas=document.createElement('canvas');canvas.width=640;canvas.height=360
 const ctx=canvas.getContext('2d');ctx.drawImage(img,0,0)
 return ctx.getImageData(100,45,1,1).data[0]<24&&ctx.getImageData(520,45,1,1).data[0]>220
 }""",preview)
 assert count('ask')==3 and not p.is_visible('#share')
 assert p.evaluate("calls.filter(x=>x[0]==='ask').at(-1).at(-1)==='1'")
 cmd('Explain this chart');fire('locked')
 assert not p.get_attribute('#snapshot','src') and count('ask')==3
 fire('focus');p.click('#historyBtn')
 assert p.inner_text('#log')=='No requests yet.'
 p.click('#back');p.click('#mic');fire('micReady')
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
 assert p.get_attribute('#mic','aria-pressed')=='false'
 fire('configured','{"provider":"basic","model":"","flags":"000010","hasKey":false}')
 meters=count('meter')
 fire('level','70')
 assert count('meter')==meters and p.locator('#shell.reduce').count()==1
 fire('focus');p.click('#commandsBtn');p.click('#tourReplay')
 for label in ('Show grid','Circle number 23','Finish tour'):
  assert p.inner_text('#tourNext')==label
  p.click('#tourNext')
  p.wait_for_timeout(80)
 assert count('act')==10 and p.is_hidden('#tour')
 # A partial can cancel an armed action, never run a replacement on its own.
 fire('focus')
 p.click('#mic');fire('micReady')
 assert p.is_visible('#mini')
 fire('uncertain','snap left')
 assert p.is_visible('#mini') and not p.input_value('#text') and count('act')==10 and not p.is_visible('#review')
 fire('focus')
 cmd('type private text');p.click('#allow')
 fire('partial','wait');p.wait_for_timeout(440)
 assert count('act')==10 and p.text_content('#state')=='Stopped'
 fire('heard','wait, snap right')
 assert p.is_visible('#review') and count('act')==10
 p.click('#cancel')
 p.click('#sessionBtn')
 p.fill('#customWake','Hey Pilot')
 p.fill('#project',r'C:\Work\Demo')
 p.fill('#shortcut','my morning')
 p.fill('#steps','Open Notepad\nType private data');p.click('#savePersonal')
 assert not count('savePersonal')
 p.fill('#steps','Open Notepad\nSnap right')
 p.select_option('#speed','100');p.select_option('#mask','left')
 p.select_option('#theme','light')
 assert p.is_checked('#companion')
 p.click('#faces button[value=fox]')
 assert p.get_attribute('#faces button[value=fox]','aria-pressed')=='true'
 snap('companions')
 p.uncheck('#companion')
 p.click('#savePersonal')
 assert count('savePersonal')==1
 assert p.evaluate("JSON.parse(calls.find(x=>x[0]==='savePersonal')[1]).avatar")=='fox'
 assert p.evaluate("JSON.parse(calls.find(x=>x[0]==='savePersonal')[1]).companion") is False
 assert 'private' not in p.evaluate("calls.find(x=>x[0]==='savePersonal')[1]")
 p.select_option('#routineList','-1')
 p.fill('#shortcut','My MORNING');p.fill('#steps','Snap left');p.click('#savePersonal')
 assert count('savePersonal')==1 and 'already' in p.inner_text('#sessionNote')
 p.fill('#shortcut','Reading time');p.click('#savePersonal')
 assert count('savePersonal')==2
 assert p.evaluate("JSON.parse(calls.filter(x=>x[0]==='savePersonal').at(-1)[1]).routines.map(r=>r.name)")==['my morning','reading time']
 p.select_option('#routineList','0')
 assert p.input_value('#steps')=='Open Notepad\nSnap right'
 snap('tools')
 p.select_option('#routineList','1')
 p.click('#removeRoutine')
 assert p.is_disabled('#steps') and count('savePersonal')==2
 p.click('#removeRoutine')
 assert p.input_value('#steps')=='Snap left' and p.is_enabled('#steps')
 p.click('#removeRoutine');p.click('#savePersonal')
 assert count('savePersonal')==3 and p.input_value('#shortcut')=='my morning'
 assert p.locator('#routineList option').count()==2
 p.click('#watchStart')
 fire('observation','20|1|0')
 assert 'top left' in p.inner_text('#changes')
 fire('target','Other app')
 assert p.is_hidden('#watchStrip')
 fire('observation','20|1|1')
 assert p.is_hidden('#watchStrip')
 cmd('Organize my downloads')
 assert p.locator('#files div').count()==3 and p.locator('#files bdi b').count()==0
 assert 'Documents' in p.inner_text('#files') and count('act')==10
 cmd('What am I pointing at?')
 assert p.inner_text('#message')=='Save' and not p.is_visible('#downloads')
 cmd('Open my project in VS Code')
 assert p.is_visible('#review') and r'C:\Work\Demo' in p.inner_text('#message')
 p.click('#cancel')
 cmd('Highlight Save')
 assert p.evaluate("calls.filter(x=>x[0]==='mark').at(-1).slice(-3,-1)")==['highlight','100']
 cmd('Start my morning')
 assert p.is_visible('#review') and 'notepad' in p.inner_text('#message').lower()
 p.click('#cancel')
 p.click('#sessionBtn');p.click('#phones')
 p.click('#receive')
 assert p.input_value('#text')=='Snap left' and count('act')==10 and not p.is_visible('#review')
 p.fill('#text','')
 fire('configured','{"provider":"cloud","model":"test","flags":"100000","hasKey":true}')
 fire('focus');cmd('Explain this chart')
 assert p.evaluate("calls.filter(x=>x[0]==='look').at(-1).slice(1)")==['image','left']
 p.click('#denyShare')
 p.click('#mic');fire('micReady')
 fire('heard','Hey Glide, click Save')
 assert not p.is_visible('#review')
 fire('heard','Hey Pilot, click Save')
 assert p.is_visible('#review')
 fire('locked')
 assert p.is_hidden('#review') and not p.input_value('#text')
 fire('focus')
 looks=count('look')
 cmd('Ask what a heap is')
 assert count('chat')==0 and count('look')==looks
 p.click('#sendChat')
 assert p.inner_text('#message')=='Open Chrome' and count('act')==10
 p.click('#sessionBtn');p.click('#phones')
 p.locator('summary:text("Send last chat reply")').click()
 assert count('sendReply')==0 and p.text_content('#replyPreview')=='Open Chrome'
 p.click('#sendReply')
 assert p.evaluate("calls.filter(x=>x[0]==='sendReply').at(-1).slice(1)")==['007','Open Chrome']
 p.click('#sessionBack')
 cmd('Follow up with examples')
 assert 'Open Chrome' in p.inner_text('#outgoing') and count('look')==looks
 p.click('#discardChat')
 assert count('chat')==1 and p.inner_text('#outgoing')==''
 fire('locked');fire('focus')
 cmd('Follow up with examples')
 assert p.is_hidden('#chatReview') and count('chat')==1
 p.evaluate('window.hold=true')
 cmd('Ask how engines work')
 p.click('#sendChat')
 assert p.inner_text('#message')=='Open' and p.text_content('#state')=='Replying'
 assert p.evaluate("JSON.parse(calls.filter(x=>x[0]==='chat').at(-1)[3]).stream")
 fire('move')
 assert p.inner_text('#message')=='Open'
 p.click('#send')
 p.evaluate('resumeChat()')
 assert p.text_content('#state')=='Stopped' and count('act')==10
 cmd('Follow up more')
 assert p.is_hidden('#chatReview')
 p.evaluate('window.hold=false')
 for request in ['Ask about engines','Follow up about fuel']:
  cmd(request);p.click('#sendChat')
 cmd('Follow up about range')
 assert 'about engines' in p.inner_text('#outgoing') and 'about fuel' in p.inner_text('#outgoing')
 p.click('#discardChat')
 # Live Guide authorizes one provider and one window. A model click
 # must become a pointer and cannot grant the model desktop control.
 fire('configured','{"provider":"gemini","model":"gemini-test","flags":"000000","hasKey":true}')
 fire('focus')
 p.evaluate("window.liveFixture=true")
 p.click('#sessionBtn')
 assert 'Gemini' in p.inner_text('#liveNotice') and 'Notepad' in p.inner_text('#liveNotice')
 p.click('#liveStart')
 assert p.is_visible('#watchStrip')
 assert p.evaluate("calls.filter(x=>x[0]==='watch').at(-1).slice(1)")==['live','Untitled — Notepad','100','gemini']
 asks=count('ask')
 cmd('Explain this chart')
 assert p.is_hidden('#share') and count('ask')==asks+1 and count('act')==10
 assert p.evaluate("calls.filter(x=>x[0]==='mark').at(-1)[2]")=='point'
 assert p.evaluate("calls.filter(x=>x[0]==='look').at(-1).slice(1)")==['live','left','gemini']
 fire('target','Other app')
 assert p.is_hidden('#watchStrip')
 cmd('Explain this chart')
 assert p.is_visible('#share') and count('ask')==asks+1
 p.click('#denyShare')
 p.click('#sessionBtn');p.check('#autoGuide');p.click('#liveStart')
 fire('observation','6|0|0')
 assert count('ask')==asks+1
 fire('observation','6|4|0');p.wait_for_timeout(100)
 assert p.evaluate("calls.filter(x=>x[0]==='look').at(-1)[1]")=='changes'
 asks+=1
 fire('observation','6|2|0')
 assert count('ask')==asks+1 and count('act')==10
 fire('watchEnd')
 fire('observation','5|1|0')
 assert count('ask')==asks+1
 assert p.is_hidden('#watchStrip')
 cmd('Explain this chart')
 assert p.is_visible('#share') and count('ask')==asks+1
 p.click('#denyShare')
 fire('configured','{"provider":"basic","model":"","flags":"000000","hasKey":false}')
 fire('focus');p.click('#mic');fire('micReady')
 placed=count("placed")
 p.evaluate("window.placements=[false,false,true]")
 before=(count('look'),count('act'),count('ask'))
 fire('partial','Circle number 23')
 p.wait_for_timeout(240)
 assert p.evaluate("calls.filter(x=>x[0]==='preview').at(-1).slice(1)")==['250','416','circle']
 fire('partial','Circle number 23 and')
 assert p.evaluate("calls.filter(x=>x[0]==='preview').at(-1)[1]")=='off'
 assert (count('look'),count('act'),count('ask'))==before
 fire('partial','Circle Details')
 p.wait_for_timeout(220)
 assert p.evaluate("calls.filter(x=>x[0]==='preview').at(-1)[1]")=='off'
 fire("focus");p.click("#sessionBtn");p.click("#watchStart");p.click("#mic");fire("micReady")
 fire('partial','Click Save')
 p.wait_for_timeout(240)
 assert p.evaluate("calls.filter(x=>x[0]==='preview').at(-1).slice(1)")==['named','save','circle']
 fire('partial','Click Save then')
 p.wait_for_timeout(220)
 assert p.evaluate("calls.filter(x=>x[0]==='preview').at(-1)[1]")=='off'
 fire('partial','Circle Details')
 fire('watchEnd')
 p.wait_for_timeout(240)
 assert p.evaluate("calls.filter(x=>x[0]==='preview').at(-1)[1]")=='off'
 assert (count('look'),count('act'),count('ask'))==before
 fire('heard','snap right then maximize')
 p.wait_for_timeout(560)
 assert count('placed')==placed+4 and count('act')==12
 p.evaluate("window.placements=[false,false,false]")
 fire('heard','snap left then scroll down')
 p.locator('#state').get_by_text('Next step',exact=True).wait_for(state='attached')
 fire('target','Unrelated dialog')
 p.wait_for_timeout(450)
 assert count('act')==13 and p.text_content('#state')=='Paused'
 fire('focus')
 asks=count('ask')
 cmd('Write Cost, tax here and underline Save')
 assert count('ink')==1 and count('ask')==asks and count('act')==13
 assert p.evaluate("calls.filter(x=>x[0]==='ink').at(-1).slice(3)")==['332,441,write,Cost, tax','490,90,@underline,']
 assert p.evaluate("calls.filter(x=>x[0]==='look').at(-1)[1]")=='labels'
 p.click('#historyBtn')
 assert 'Cost, tax' not in p.inner_text('#log') and 'Screen note' in p.inner_text('#log')
 p.click('#back')
 cmd('Clear annotations')
 assert p.text_content('#state')=='Cleared'
 fire('configured','{"provider":"gemini","model":"gemini-test","flags":"000000","hasKey":true}')
 fire('focus');p.click('#sessionBtn');p.click('#liveStart')
 p.evaluate("window.inkResponse={kind:'annotate',marks:[{shape:'highlight',x:50,y:200,text:'Axis'}],note:'Reading the scale.'}")
 cmd('Annotate this chart')
 assert count('ink')==2 and count('act')==13 and p.text_content('#state')=='On screen'
 p.evaluate("window.inkResponse.marks[0].action='click'")
 cmd('Annotate this chart')
 assert count('ink')==2 and count('act')==13 and p.text_content('#state')=='Paused'
 p.evaluate("delete window.inkResponse.marks[0].action;window.holdInk=true")
 cmd('Annotate this chart')
 eventually("typeof window.releaseInk==='function'")
 fire('target','Different app')
 p.evaluate("window.releaseInk()")
 p.wait_for_timeout(100)
 assert count('ink')==2 and count('act')==13 and p.is_hidden('#watchStrip')
 fire('configured','{"provider":"basic","model":"","flags":"000000","hasKey":false}')
 fire('focus');p.click('#sessionBtn')
 p.click('#board');p.fill('#math','2x = 12');p.click('#writeStep')
 assert p.input_value('#math')==''
 p.wait_for_timeout(700);p.click('#rewind');assert p.is_disabled('#rewind')
 p.click('#exitBoard');p.click('#teach')
 cmd('Snap left');p.click('#allow');p.wait_for_timeout(520)
 p.click('#endLesson')
 assert p.input_value('#steps')=='Snap left'
 p.fill('#shortcut','My placement')
 p.locator('summary:text("Share a routine")').click()
 p.click('#exportSkill');p.fill('#steps','')
 p.click('#importSkill');assert p.input_value('#steps')=='Snap left'
 p.click('#phones');p.check('#allowPhone');p.click('#sessionBack')
 cmd('Type document')
 assert p.is_hidden('#phoneReview')
 p.click('#cancel')
 p.evaluate('window.badNonce=true')
 cmd('Snap left');p.click('#phoneReview')
 assert p.text_content('#state')=='Cancelled' and count('act')==14
 p.evaluate('window.badNonce=false')
 cmd('Maximize');p.click('#phoneReview');p.wait_for_timeout(500)
 assert count('act')==15 and count('reviewMove')==2
 p.click('#sessionBtn')
 p.locator('summary:text("Offline speech")').click()
 p.select_option('#speechInput','whisper');p.select_option('#language','te');p.check('#piper')
 p.check('#offlineNav');p.fill('#customWake','Hey Pilot')
 p.click('#savePersonal');p.click('#sessionBack')
 p.fill('#text','');p.click('#mic');fire('micReady')
 assert p.evaluate("calls.filter(x=>x[0]==='mic').at(-1).slice(-2)")==['whisper','te']
 fire('whisper','{"text":"Snap right"}')
 p.wait_for_timeout(140)
 assert p.input_value('#text')=='Snap right' and count('act')==15
 p.fill('#text','')
 fire('whisper','{"text":"Hey Pilot, ఎడమ వైపు పెట్టు"}')
 eventually("calls.filter(x=>x[0]==='act').length===16")
 assert p.evaluate("calls.filter(x=>x[0]==='act').at(-1)[3]")=='snap left'
 fire('whisper','{"text":"ఆపు"}')
 assert p.text_content('#state')=='Stopped'
 fire('locked');fire('whisper','{"text":"stale"}')
 assert p.input_value('#text')==''
 fire('configured','{"provider":"basic","model":"","flags":"000000","hasKey":false}')
 fire('focus')
 asks=count('ask')
 cmd('Note Click Send; Review expenses')
 assert p.evaluate("calls.filter(x=>x[0]==='notes').at(-1).slice(2)")==['Click Send','Review expenses']
 assert count('act')==16 and count('ask')==asks and p.is_hidden('#share')
 p.click('#historyBtn')
 assert 'Review expenses' not in p.inner_text('#log')
 p.click('#back')
 cmd('Activate button Save')
 assert p.is_visible('#review') and p.evaluate("calls.filter(x=>x[0]==='mark').at(-1)[6]")=='invoke'
 fire('heard','glide approve');p.wait_for_timeout(410)
 assert count('act')==16
 p.click('#cancel')
 fire('configured','{"provider":"gemini","model":"gemini-test","flags":"000000","hasKey":true}')
 fire('focus')
 p.evaluate("window.holdInk=false;window.inkResponse={kind:'notes',cards:['First item','Second item']}")
 cmd('Summarize this window')
 assert p.is_visible('#share') and count('ask')==asks
 p.click('#shareOnce')
 eventually("calls.filter(x=>x[0]==='notes').length===2")
 assert count('act')==16
 p.evaluate("window.inkResponse.action='click'")
 cmd('Summarize this window')
 p.click('#shareOnce')
 p.wait_for_timeout(120)
 assert count('notes')==2 and count('act')==16 and p.text_content('#state')=='Paused'
 fire('configured','{"provider":"local","model":"test","flags":"000000","hasKey":false}')
 fire('focus')
 cmd('Move Atlas to the left in background')
 assert p.is_visible('#review') and count('moveWindow')==0
 fire('heard','glide approve')
 assert count('moveWindow')==0
 p.click('#allow');p.wait_for_timeout(580)
 assert count('moveWindow')==1 and count('verifyMove')==1 and p.text_content('#state')=='Verified'
 fire('focus');p.click('#sessionBtn')
 p.evaluate("document.querySelector('#speechInput').closest('details').open=true")
 p.select_option("#speechInput","windows");p.click("#savePersonal")
 p.locator('summary:text("Talk with a local model")').click()
 p.evaluate('window.converse=true;window.holdTalk=true')
 p.click('#talkStart');fire('micReady')
 before=(count('look'),count('act'),count('ask'),count('planMove'))
 fire('heard','What can you do')
 assert p.evaluate("calls.some(x=>x[0]==='phrase'&&x[1]==='Try this.')")
 fire('partial','Try this')
 fire('partial','Explain another way')
 p.evaluate("window.holdTalk=false;window.resumeTalk()")
 p.wait_for_timeout(100)
 assert count('phrase')==1
 fire('heard','Open Chrome')
 assert p.evaluate("calls.filter(x=>x[0]==='phrase').length===3")
 fire('quiet')
 chats=count('chat')
 fire('heard','Open Chrome.')
 assert count('chat')==chats
 fire('heard','How does it work')
 assert p.evaluate("JSON.parse(calls.filter(x=>x[0]==='chat').at(-1)[3]).messages.length")==4
 fire('heard','stop listening')
 assert p.evaluate("calls.filter(x=>x[0]==='mic').at(-1)[1]")=='off'
 assert (count('look'),count('act'),count('ask'),count('planMove'))==before
 # A voice grant belongs to a single request. It cannot be granted by
 # hypotheses, ordinary approvals, a stale color phrase or a cloud config.
 def confirm():
  code=p.text_content("#hint").split("“")[1].split("”")[0]
  assert code.startswith('glide ') and len(code.split())==4,code
  fire('heard',code)
 fire('configured','{"provider":"local","model":"test","flags":"000000","hasKey":false}')
 fire('toggleMic');fire('micReady')
 old=count('watch')
 fire('partial','Follow visible text')
 fire('heard','Follow visible text')
 fire('heard','glide approve')
 assert count('watch')==old
 fire('heard','Follow visible text')
 assert p.text_content('#state')=='Voice review',(p.text_content('#state'),errors,p.evaluate('calls.slice(-4)'))
 confirm()
 assert p.evaluate("calls.filter(x=>x[0]==='watch').at(-1).slice(1)")==['read','Untitled — Notepad','100','']
 fire('heard','stop')
 fire('heard','Start hands free');confirm()
 assert p.get_attribute('#mic','aria-pressed')=='true'
 # Natural requests and follow-ups stay in the active window.
 n=count('act')
 fire('partial','Show me more')
 assert count('act')==n
 fire('heard','Show me more')
 fire('heard','A little further')
 fire('heard','The other way')
 assert p.evaluate("calls.filter(x=>x[0]==='act').slice(-3).map(x=>x[3])")==['down','down','up']
 fire('target','Another app')
 fire('heard','Again')
 assert count('act')==n+3
 fire('heard','Where can I find the Save button?')
 fire('heard','Circle it')
 assert p.evaluate("calls.filter(x=>x[0]==='mark').at(-1)[7]")=='circle'
 assert count('act')==n+3
 before=count('moveWindow')
 fire('heard','scroll Atlas down in background')
 assert p.is_visible('#review') and count('moveWindow')==before
 confirm();p.wait_for_timeout(560)
 assert count('moveWindow')==before+1 and p.text_content('#state')=='Verified'
 fire('heard','explain as I scroll')
 stale=p.text_content('#hint').split('“')[1].split('”')[0]
 fire('target','New app')
 fire('heard',stale)
 assert p.is_hidden('#watchStrip')
 old=count('watch')
 fire('heard','explain as I scroll')
 assert count('watch')==old
 confirm()
 assert p.evaluate("calls.filter(x=>x[0]==='watch').at(-1).slice(1,5)")==['live','Untitled — Notepad','100','local']
 assert p.evaluate("calls.filter(x=>x[0]==='watch').at(-1).at(-1)")=='voice'
 asks=count('ask')
 fire('soundStart');fire('observation','6|4|0')
 assert count('ask')==asks
 p.wait_for_timeout(950)
 fire('observation','6|4|0');p.wait_for_timeout(150)
 assert count('ask')==asks+1
 fire('heard','stop listening')
 assert p.is_hidden('#watchStrip')
 fire('toggleMic');fire('micReady')
 prior=(count('look'),count('chat'),count('act'))
 fire('heard','How does gravity work?')
 assert p.text_content('#state')=='Voice review' and prior==(count('look'),count('chat'),count('act'))
 confirm()
 assert (count('look'),count('chat'),count('act'))==(prior[0],prior[1]+1,prior[2])
 assert p.evaluate("JSON.parse(calls.filter(x=>x[0]==='chat').at(-1)[3]).messages.at(-1).content")=='How does gravity work?'
 fire('heard','stop listening')
 fire('toggleMic');fire('micReady')
 mic=count('mic')
 fire('heard','start local conversation');confirm()
 assert count('mic')==mic and 'Ask a question' in p.text_content('#message')
 fire('heard','stop listening')
 fire('configured','{"provider":"gemini","model":"test","flags":"000000","hasKey":true}')
 fire('toggleMic');fire('micReady')
 old=count('watch')
 fire('heard','explain as I scroll')
 assert count('watch')==old and p.text_content('#state')=='Local model required'
 fire('heard','stop listening')
 # Skip the temporary marker only for instant, hands-free scrolling.
 fire('focus');p.click('#mic');fire('micReady')
 fire('heard','scroll down')
 p.wait_for_timeout(420)
 assert p.evaluate("calls.filter(c=>c[0]==='mark').at(-1).at(-1)==='instant'")
 fire('heard','stop listening');fire('focus')
 cmd('scroll down')
 assert p.is_visible('#review') and p.evaluate("calls.filter(c=>c[0]==='mark').at(-1).at(-1)!=='instant'")
 fire('stop');p.click('#sessionBtn');p.click('#micCheck');fire('check:micReady')
 fire('check:heard','open pictures');fire('locked');fire('check:heard','snap right')
 assert not p.text_content('#micPrompt') and not p.text_content('#micScore')
 # A fresh installation can describe visible controls with no model.
 fire('focus')
 fire('configured','{"provider":"basic","model":"","flags":"000000","hasKey":false}')
 fire('dockMic');fire('micReady')
 old=count('act'),count('ask'),count('chat')
 fire('heard','What can you see here?')
 p.wait_for_timeout(120)
 assert p.evaluate("calls.filter(c=>c[0]==='notes').at(-1).at(-1)==='Visible controls · Save'")
 assert old==(count('act'),count('ask'),count('chat'))
 fire('heard','Stop listening.')
 # Existing startup grants remain read-only.
 p.goto((root/'dist/Windows/panel.html').as_uri()+'?startup#launch')
 eventually("calls.some(x=>x[0]==='mic'&&x[1]==='on')")
 fire('micReady')
 fire('heard','snap left');p.wait_for_timeout(450)
 assert p.is_hidden('#review')
 assert count('mic')==1 and not count('watch') and not count('act')
 fire('heard','Stop listening')
 assert p.evaluate("calls.filter(x=>x[0]==='mic').at(-1)[1]")=='off'
 # A missing or mismatched device must never silently fall back to the default.
 p.goto((root/'dist/Windows/panel.html').as_uri()+'#pinned')
 p.evaluate('''() => {const bridge=window.hostBridge;window.hostBridge=async msg=>{
  if(msg.includes('|mic|on|')){window.hostBridge=bridge;throw Error('input unavailable')}
  return bridge(msg)
 }}''')
 fire('dockMic')
 eventually("document.getElementById('mic').getAttribute('aria-pressed')==='false' && !document.getElementById('fixMic').hidden")
 assert 'Could not start' in p.inner_text('#message')
 fire('dockMic');fire('micError','Selected mic unavailable.')
 assert p.is_visible('#fixMic') and not count('act')
 p.click('#fixMic')
 assert p.input_value('#inputDevice')=='lost'
 p.select_option('#inputDevice','headset')
 p.click('#micCheck')
 assert p.evaluate("calls.filter(c=>c[0]==='mic').at(-1).slice(1)")==['test','embedded','en','headset']
 # A slow model load must not get reported as a muted microphone. Run the
 # recorded JS deadline callback without waiting 30 real seconds.
 p.evaluate("""() => {window.originalTimer=window.setTimeout;window.checkTimers=[];
  window.setTimeout=function(fn,ms,...args){const id=originalTimer.call(window,fn,ms,...args);
   if(ms===30000)checkTimers.push({fn,id});return id;};}""")
 fire('check:timeout')
 assert 'did not start' in p.inner_text('#micPrompt')
 p.click('#micCheck')
 assert p.evaluate("checkTimers.length===1")
 fire('check:micReady')
 assert p.evaluate("checkTimers.length===2")
 fire('check:micReady')
 assert p.evaluate("checkTimers.length===2") # duplicate ready cannot extend a test
 p.evaluate("checkTimers[0].fn()") # startup timeout cannot end the active phrase test
 assert p.is_visible('#micLevel')
 p.evaluate("checkTimers.at(-1).fn()")
 assert 'No signal' in p.inner_text('#micPrompt')
 p.click('#micCheck')
 p.evaluate("checkTimers[1].fn()") # a queued timeout from the previous session is stale
 assert p.is_visible('#micLevel')
 fire('check:micReady');fire('check:level','4');fire('check:timeout')
 assert 'Input level moved' in p.inner_text('#micPrompt')
 p.click('#micCheck')
 fire('check:micReady');fire('check:level','50');fire('check:soundStart');fire('check:timeout')
 assert 'Speech was detected' in p.inner_text('#micPrompt')
 p.click('#micCheck');fire('check:micReady')
 fire('check:heard','turn it over');fire('check:uncertain','snap right');fire('check:unclear')
 assert 'None of the test phrases matched' in p.inner_text('#micPrompt')
 assert '0 of 3' in p.inner_text('#micScore') and p.is_hidden('#micLevel')
 fire('check:micReady');fire('check:heard','Show grid') # a late event cannot restart testing
 assert p.is_hidden('#micLevel') and '0 of 3' in p.inner_text('#micScore')
 p.click('#micCheck')
 fire('check:heard','Open Pictures')
 assert 'Starting' in p.inner_text('#micPrompt')
 fire('check:micReady')
 for i,phrase in enumerate(('Open Pictures','Snap right','Show grid')):
  assert p.locator('#micSteps .complete').count()==i
  fire('check:heard',phrase)
 assert p.is_hidden('#micSteps')
 assert 'All test phrases matched' in p.inner_text('#micPrompt')
 assert '3 of 3' in p.inner_text('#micScore')
 assert p.evaluate("calls.filter(c=>c[0]==='mic').at(-1)[1]")== 'off'
 assert not count('act') and not count('ask') and not count('chat')
 p.evaluate("window.setTimeout=window.originalTimer")
 p.click('#saveVoice')
 assert p.evaluate("JSON.parse(calls.filter(c=>c[0]==='savePersonal').at(-1)[1]).inputDevice")== 'headset'
 p.click('#sessionBack');p.click('#mic')
 assert p.evaluate("calls.filter(c=>c[0]==='mic').at(-1).slice(1)")==['on','embedded','en','headset']
 fire('micReady')
 for _ in range(3):
  fire('draft','troops');fire('unclear')
 assert p.is_visible('#fixMic') and not p.text_content('#heard')
 assert not count('act') and not count('ask')
 snap('mic-recovery')
 fire('heard','Can you scroll down a little?')
 eventually("calls.filter(c=>c[0]==='act').length===1")
 assert p.is_hidden('#fixMic')
 fire('heard','Stop listening.')
 # Automatic standby requires a separate explicit choice. It filters
 # unaddressed speech before the panel, model or desktop sees a request.
 p.goto((root/'dist/Windows/panel.html').as_uri()+'?voice#standby')
 eventually("calls.some(x=>x[0]==='mic'&&x[1]==='on')")
 fire('micReady')
 assert p.text_content('#state')=='Standby'
 fire('partial','Hey SkyGlide, point to number 4')
 fire('draft','Hey SkyGlide, scroll down')
 fire('uncertain','Hey SkyGlide, scroll down')
 fire('heard','Open Pictures')
 fire('heard','Hey glider, scroll down')
 fire('heard','What is gravity?')
 assert not any(count(op) for op in ['act','mark','ask','look','chat','preview'])
 assert not p.text_content('#heard') and not p.input_value('#text')
 fire('heard','Hey, Sky Glide. Scroll down.')
 eventually("calls.some(c=>c[0]==='act')")
 fire('heard','The other way.')
 assert p.evaluate("calls.filter(c=>c[0]==='act').map(c=>c[3])")==['down','up']
 fire('heard','Go to sleep.')
 fire('heard','Scroll down')
 assert count('act')==2 and p.text_content('#state')=='Standby'
 assert p.get_attribute('#mic','aria-pressed')=='true'
 fire('heard','Hey Glide!')
 assert p.text_content('#state')=='Listening'
 fire('heard','Snap left')
 eventually("calls.filter(c=>c[0]==='act').length===3")
 p.evaluate("window.nowBefore = performance.now.bind(performance); performance.now=()=>nowBefore()+16000")
 fire('heard','Snap right')
 assert count('act')==3 and p.text_content('#state')=='Standby'
 fire('heard','Hey SkyGlide, type example')
 assert p.is_visible('#review') and count('act')==3
 fire('heard','Go to sleep')
 assert p.is_hidden('#review')
 fire('heard','Stop listening.')
 fire('heard','Hey Glide, scroll down')
 assert count('act')==3 and p.get_attribute('#mic','aria-pressed')=='false'
 fire('focus');p.click('#sessionBtn');p.locator('#speechChoices > summary').click()
 assert p.input_value('#micStart')=='standby'
 p.select_option('#speechInput','whisper')
 assert p.is_disabled('#micStart') and p.input_value('#micStart')=='off'
 p.select_option('#speechInput','embedded')
 p.select_option('#micStart','standby')
 p.click('#saveVoice')
 assert p.evaluate("JSON.parse(calls.filter(c=>c[0]==='savePersonal').at(-1)[1]).standby")
 fire('micReady')
 assert p.text_content('#state')=='Standby'
 fire('heard','Hey Glide')
 fire('locked');fire('heard','Scroll down')
 assert count('act')==3 and p.get_attribute('#mic','aria-pressed')=='false'
 # Only the bundled decoder's exact, final standalone wake can accept
 # lower confidence. No desktop work or mic change comes from that event.
 def standby_fixture(mode='standby',route='embedded'):
  p.goto((root/'dist/Windows/panel.html').as_uri()+'?wake='+mode+'#'+mode)
  eventually("r=>calls.some(x=>x[0]==='mic'&&x[1]==='on'&&x[2]===r)",arg=route)
  fire('micReady')
  assert p.text_content('#state')=='Standby'
 def short_wake():
  fire('embeddedUncertain',' Hey, Sky Glide. ')
  assert p.text_content('#state')=='Listening'
 standby_fixture()
 for event,words in [
     ('draft','Hey SkyGlide'),('partial','Hey SkyGlide'),('uncertain','Hey SkyGlide'),
     ('unclear',''),('whisper','{"text":"Hey SkyGlide"}'),
     ('embeddedUncertain','hey glide'),('embeddedUncertain','Hey SkyGlider'),
     ('embeddedUncertain','they said hey skyglide'),('embeddedUncertain','Hey SkyGlide. Scroll down'),
     ('embeddedUncertain','Hey SkyGlide2'),('embeddedUncertain','')]:
  fire(event,words)
  assert p.text_content('#state')=='Standby'
 baseline={op:count(op) for op in ['mic','act','arm','preview','look','ask','chat']}
 short_wake()
 fire('draft','Circle number 23')
 fire('embeddedUncertain','Scroll down')
 assert baseline=={op:count(op) for op in baseline}
 assert not p.input_value('#text') and not p.text_content('#heard')
 fire('heard','Scroll down')
 eventually("calls.filter(c=>c[0]==='act').length===1")
 fire('heard','Stop')
 fire('heard','Snap left')
 assert count('act')==1 and p.text_content('#state')=='Stopped'
 short_wake()
 p.evaluate("window.wakeClock=performance.now.bind(performance);performance.now=()=>wakeClock()+5100")
 fire('heard','Scroll down')
 assert count('act')==1 and p.text_content('#state')=='Standby'
 p.evaluate("performance.now=wakeClock")
 short_wake();fire('target','Changed foreground')
 fire('heard','Scroll down')
 assert count('act')==1 and p.text_content('#state')=='Standby'
 short_wake();fire('voiceAnchorLost')
 fire('heard','Scroll down')
 assert count('act')==1 and p.text_content('#state')=='Standby'
 short_wake();fire('dockMic');fire('embeddedUncertain','Hey SkyGlide')
 assert p.get_attribute('#mic','aria-pressed')=='false'
 fire('dockMic');fire('micReady');fire('heard','Scroll down')
 assert count('act')==1 and p.text_content('#state')=='Standby'
 short_wake();fire('heard','Type example')
 assert p.is_visible('#review') and count('act')==1
 fire('embeddedUncertain','Glide approve')
 assert p.is_visible('#review') and count('act')==1
 fire('heard','Stop listening')
 assert p.is_hidden('#review') and p.get_attribute('#mic','aria-pressed')=='false'
 fire('dockMic');fire('micReady');short_wake();fire('locked');fire('heard','Scroll down')
 assert count('act')==1 and p.get_attribute('#mic','aria-pressed')=='false'
 standby_fixture('standbyCustom')
 fire('embeddedUncertain','Hey Pilot')
 fire('embeddedUncertain','Hey SkyGlide')
 assert p.text_content('#state')=='Standby'
 standby_fixture('standbyWindows','windows')
 fire('embeddedUncertain','Hey SkyGlide')
 fire('uncertain','Hey SkyGlide')
 assert p.text_content('#state')=='Standby'
 fire('heard','Hey SkyGlide')
 assert p.text_content('#state')=='Listening' and count('act')==0
 p.goto((root/'dist/Windows/panel.html').as_uri()+'?wake=missing#standbyUnavailable')
 eventually("calls.some(x=>x[0]==='embeddedSpeech')")
 fire('embeddedUncertain','Hey SkyGlide')
 assert count('mic')==0 and p.get_attribute('#mic','aria-pressed')=='false'
 print('PASS: bounded bundled final wake, no draft actions, and stale/session/provider rejection')
 # Reviewed navigation: exercise the same built panel as the desktop host.
 # Only the OS/device responses are fixtures. No screenshots or model used.
 p.goto((root/'dist/Windows/panel.html').as_uri()+'?reviewed')
 eventually("calls.some(x=>x[0]==='init')")
 def reviewed(step):
  eventually("s=>document.querySelector('#planList [aria-current=step]')?.textContent.includes(s)&&!document.querySelector('#review').hidden",arg=step)
 def acted():return p.evaluate("calls.filter(c=>c[0]==='act').map(c=>c.slice(2,4))")
 cmd('Walk me through zoom in then click Save')
 assert not acted() and p.is_hidden('#planCard') and p.text_content('#state')=='Paused'
 cmd('Walk me through open Calculator then snap right')
 reviewed('Open Calculator')
 assert p.locator('#planList li').count()==2 and not acted()
 # Change a visible step. No old action should start or inherit approval.
 p.select_option('#planEdit','Open Notepad');reviewed('Open Notepad')
 p.evaluate("window.earlyTarget='Notepad'")
 p.click('#allow');reviewed('Snap right')
 assert acted()==[['open','notepad']]
 p.select_option('#planEdit','Snap left');reviewed('Snap left')
 p.click('#allow');eventually("document.querySelector('#state').textContent==='Plan complete'")
 assert acted()==[['open','notepad'],['window','snap left']]
 assert count('placed') and count('launched') and p.is_hidden('#planCard')
 assert count('chat')==0 and count('ask')==0
 cmd('Walk me through zoom in then scroll down')
 reviewed('Zoom in');fire('target','Other window')
 assert p.is_hidden('#review') and p.is_hidden('#planCard') and len(acted())==2
 cmd('Walk me through zoom in then scroll down')
 reviewed('Zoom in');p.click('#allow');fire('stop')
 p.wait_for_timeout(420)
 assert len(acted())==2 and p.is_hidden('#planCard')
 # Spoken steering retains the unexecuted tail. Old one-time phrases,
 # generic approvals, and ordinary speech must not execute or replace it.
 p.click('#mic');fire('micReady');fire('heard','Walk me through zoom in then scroll down')
 reviewed('Zoom in')
 def code():
  hint=p.text_content('#hint')
  return hint.split('“')[1].split('”')[0]
 first=code();fire('heard','glide approve');assert len(acted())==2
 fire('heard','change this step to zoom out');reviewed('Zoom out');second=code()
 assert first!=second
 fire('heard',first);fire('heard','open calculator')
 assert len(acted())==2 and p.is_visible('#review')
 fire('heard',second);reviewed('Scroll down')
 assert acted()[-1]==['key','zoom out']
 fire('heard','change this step to click Send')
 assert p.is_hidden('#planCard') and p.is_hidden('#review') and len(acted())==3
 fire('heard','Walk me through zoom in then scroll down');reviewed('Zoom in')
 fire('locked');fire('heard',code() if p.is_visible('#review') else second)
 assert len(acted())==3 and p.is_hidden('#planCard')
 # A later step can be dropped without repeating a completed step, or
 # authorizing the current one. Verify the actual panel command surfaces.
 p.goto((root/'dist/Windows/panel.html').as_uri()+'?trim')
 eventually("calls.some(x=>x[0]==='init')")
 p.click('#mic');fire('micReady')
 fire('focus');cmd('Walk me through zoom in then zoom out then scroll down then scroll up')
 reviewed('Zoom in');first=code();p.click('#allow');reviewed('Zoom out');second=code()
 assert p.is_visible('#planDrop') and acted()==[['key','zoom in']]
 fire('partial','drop last step');fire('uncertain','drop last step');fire('draft','drop last step')
 assert p.locator('#planList li').count()==4
 p.dispatch_event('#allow','pointerdown') # original press held during a spoken edit
 fire('heard','drop last step');eventually("document.querySelectorAll('#planList li').length===3")
 reviewed('Zoom out');third=code()
 assert len({first,second,third})==3 and 'Scroll up' not in p.text_content('#planList')
 p.dispatch_event('#allow','click');assert p.is_visible('#review') and acted()==[['key','zoom in']]
 assert 'Finished' in p.text_content('#planList li:first-child')
 fire('heard',second);fire('heard','Glide approve')
 assert acted()==[['key','zoom in']] and p.is_visible('#review')
 # Typed removal of the final queued step cannot erase the current step.
 cmd('Drop last step');reviewed('Zoom out')
 assert p.locator('#planList li').count()==2 and p.is_hidden('#planDrop')
 fourth=code();assert fourth!=third
 fire('heard','Drop last step');fire('heard',third);assert fourth==code()
 fire('heard',fourth);eventually("document.querySelector('#state').textContent==='Plan complete'")
 assert acted()==[['key','zoom in'],['key','zoom out']]
 # The button also supports keyboard activation. A new window with the
 # same title must not inherit the ticket even before its foreground event.
 fire('focus');cmd('Walk me through zoom in then zoom out');reviewed('Zoom in')
 p.evaluate("window.foregroundId='different-hwnd'")
 p.locator('#planDrop').focus();p.keyboard.press('Enter')
 eventually("document.querySelector('#state').textContent==='Paused'")
 assert p.is_hidden('#review') and len(acted())==2
 # Revocation may be asynchronous. A concurrent Stop, lock or focus event
 # wins; resolving the old host request must not revive the shorter plan.
 for event_name in ('stop','target','locked'):
  fire('focus');cmd('Walk me through zoom in then scroll down');reviewed('Zoom in')
  p.evaluate("delete window.releasePlanStop;window.holdPlanStop=true")
  p.click('#planDrop');eventually("typeof window.releasePlanStop==='function'")
  assert p.is_hidden('#review')
  fire(event_name,'Changed');p.evaluate('window.releasePlanStop()');p.wait_for_timeout(60)
  assert p.is_hidden('#review') and p.is_hidden('#planCard') and len(acted())==2
 assert not count('ask') and not count('chat')
 print('PASS: shorten reviewed plans by voice, keyboard, or typed command; no stale approvals, repeated steps, or target drift')
 assert not errors,errors
 # Standby, annotation and local dictation all exercised through the same
 # mic events as Windows; only the OS bridge is simulated.
 p.goto((root/'dist/Windows/panel.html').as_uri()+'?writing#standby')
 eventually("calls.some(c=>c[0]==='mic'&&c[1]==='on')")
 fire('micReady');fire('heard','Write on screen: not addressed')
 assert not count('ink')
 fire('heard','Hey SkyGlide, write on screen: Check the totals.')
 eventually("calls.some(c=>c[0]==='ink')")
 assert p.evaluate("calls.find(c=>c[0]==='ink').at(-1)")=='500,425,write,Check the totals.'
 assert not count('act') and not count('ask')
 fire('heard','Clear screen writing');assert p.text_content('#state')=='Cleared'
 # Screen writing must not depend on cursor position, a keyboard shortcut,
 # window screenshot, cloud key or model response.
 fire('heard','Hey Glide, snap left')
 eventually("calls.some(c=>c[0]==='act'&&c[3]==='snap left')")
 fire('heard','Dictate in Notepad: Draft text; never Press Enter.')
 eventually("!!document.querySelector('#dictation:not([hidden])')")
 first=code()
 assert p.text_content('#dictation')=='Draft text; never Press Enter.'
 assert p.is_hidden('#allow') and not count('notepadWrite')
 fire('heard','Glide approve');fire('heard','Open Terminal')
 assert not count('notepadWrite') and p.is_visible('#dictation')
 fire('heard','Stop');fire('heard',first)
 assert p.is_hidden('#dictation') and not count('notepadWrite')
 fire('heard','Dictate in Notepad: This stays local.')
 eventually("!!document.querySelector('#dictation:not([hidden])')")
 second=code();assert second!=first
 fire('heard',first);assert not count('notepadWrite')
 p.evaluate("window.changedEditor=true")
 fire('heard',second)
 eventually("document.querySelector('#state').textContent==='Paused'")
 assert count('notepadWrite')==1 and p.is_hidden('#dictation')
 assert p.evaluate("calls.filter(c=>c[0]==='notepadWrite').at(-1)")==['notepadWrite','61']
 p.evaluate("window.changedEditor=false")
 fire('heard','Dictate in Notepad: Finish the checklist.')
 eventually("!!document.querySelector('#dictation:not([hidden])')")
 third=code();fire('heard',third);fire('partial','Stop');fire('heard','Stop')
 p.wait_for_timeout(420)
 assert count('notepadWrite')==1 and p.is_hidden('#dictation')
 p.evaluate('window.waitNotepad=true')
 fire('heard','Dictate in Notepad: Switch away during review.')
 eventually("typeof window.resumeNotepad==='function'")
 fire('target','Other site')
 p.evaluate('window.waitNotepad=false;window.resumeNotepad()')
 assert p.is_hidden('#dictation')
 fire('heard','Dictate in Notepad: Only a plain local line.')
 eventually("!!document.querySelector('#dictation:not([hidden])')")
 fire('heard',code());eventually("document.querySelector('#state').textContent==='Text inserted'")
 assert count('notepadWrite')==2 and count('act')==1
 assert not count('ask') and not count('chat') and not count('sendReply')
 fire('heard','Stop listening');assert p.get_attribute('#mic','aria-pressed')=='false'
 assert not errors,errors
 print('PASS: voice standby, centered local ink, window snap, and one-use Notepad dictation')
 print('PASS: two-step reviewed plan, redirects, fresh spoken approval, foreground change, stop, and lock')
 print('PASS: one microphone, retry, approval, interruption, voice, focus changes, model continuation, history and compact panel')
 b.close()

# Run responsive checks with a fresh browser so model settings and fixtures
# from the session tests cannot leak into the public demo.
subprocess.run([sys.executable, str(root/'tests/interface.py')], cwd=root, check=True)
