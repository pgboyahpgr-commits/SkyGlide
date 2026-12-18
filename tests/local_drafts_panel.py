"""Exercise the packaged panel with an explicit localhost fixture, not a real microphone/model."""
import os, subprocess, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
subprocess.run([sys.executable,'windows/build.py','--ui'],cwd=root,check=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROME'),args=['--no-sandbox','--disable-gpu'])
 p=b.new_page(viewport={'width':420,'height':720},reduced_motion='reduce')
 p.add_init_script("""window.calls=[];window.hostBridge=async msg=>{
 const [,op,...args]=msg.split('|').map(decodeURIComponent);calls.push([op,...args]);
 if(op==='config')return {provider:'basic',model:'',flags:'000000'};
 if(op==='bundledPlanner')return location.search==='?bundle'?'qwen2.5':false;
 if(op==='bundledPlan'){if(window.hold)await new Promise(r=>window.release=r);
 return JSON.stringify({done:true,message:{content:JSON.stringify({steps:window.modelIds||['calculator','right']})}});}

 if(op==='localPlan'){if(window.modelDown)throw Error('Local planner unavailable');if(window.hold)await new Promise(r=>window.release=r);
 return JSON.stringify({done:true,message:{content:JSON.stringify({steps:window.modelIds||['calculator','right']})}});}
 if(op==='init')return 'Untitled - Notepad'; if(op==='personal')return '{}';
 if(op==='look')return {title:'Untitled',windowId:'1',id:1,labels:[]}; return true;
 }""")
 p.goto((root/'dist/Windows/panel.html').as_uri())
 def js(s,a=None):return p.evaluate(s,a)
 def count(op):return js('o=>calls.filter(c=>c[0]===o).length',op)
 def wait(expr):
  end=time.monotonic()+5
  while not js(expr):
   if time.monotonic()>end:raise AssertionError(expr+' / '+str(js("document.querySelector('#state').textContent")))
   p.wait_for_timeout(25)
 def submit(t):
  js("(t)=>{let x=document.querySelector('#text'); x.value=t; document.querySelector('#send').click()}",t)
 def event(n,d=''):js("([n,d])=>signal(n,d)",[n,d])
 def stop():event('stop');p.wait_for_timeout(20)
 def box(on):js("v=>{let box=document.querySelector('#useLocalDraftModel');box.checked=v;box.dispatchEvent(new Event('change'))}",on)
 def preset(key):js("v=>{let sel=document.querySelector('#localDraftPreset');sel.value=v;sel.dispatchEvent(new Event('change'))}",key)
 def plan():return js("document.querySelector('#planList').textContent")
 wait("calls.some(c=>c[0]==='config')")
 event('focus')
 submit('Draft a plan to open my calculator then place it in the middle')
 wait("!document.querySelector('#planCard').hidden");assert 'Open Calculator' in plan() and 'Center' in plan()
 assert count('act')==count('localPlan')==count('ask')==0
 stop()
 ask='Draft a plan to kindly bring up calculator then position it on the right'
 submit(ask);wait("document.querySelector('#state').textContent==='No plan'");assert not count('localPlan')
 box(True);submit(ask);wait("!document.querySelector('#planCard').hidden")
 assert count('localPlan')==1 and 'Snap right' in plan() and not count('act')
 assert js("calls.filter(c=>c[0]==='localPlan').at(-1).slice(2).join() === 'compact'")
 stop();preset('expanded');submit(ask);wait("!document.querySelector('#planCard').hidden")
 assert js("calls.filter(c=>c[0]==='localPlan').at(-1).slice(2).join() === 'expanded'") and 'Snap right' in plan() and not count('act')
 stop();js("window.modelDown=true");submit(ask);wait("document.querySelector('#state').textContent==='No plan'")
 assert js("document.querySelector('#planCard').hidden") and not count('ask') and not count('act')
 js("window.modelDown=false;window.hold=true");submit(ask);wait("typeof window.release==='function'")
 preset('compact');preset('expanded');js("release()");wait("document.querySelector('#state').textContent==='No plan'")
 assert js("document.querySelector('#planCard').hidden") and not count('act')
 js("delete window.release;window.hold=false")
 stop();js("window.modelIds=['notepad','right']")
 submit(ask);wait("document.querySelector('#state').textContent==='No plan'");assert not count('act')
 js("window.hold=true");submit(ask);wait("typeof window.release==='function'")
 event('stop');js("release()");p.wait_for_timeout(60);assert js("document.querySelector('#planCard').hidden") and not count('act')
 js("delete window.release");submit(ask);wait("typeof window.release==='function'")
 event('target','New window');js("release()");p.wait_for_timeout(60);assert js("document.querySelector('#planCard').hidden") and not count('act')
 # A final spoken command can reach the same offline draft without a magic prefix.
 box(False);event('focus');js("document.querySelector('#mic').click()");event('micReady')
 event('heard','Launch my text editor then place it in the middle')
 wait("!document.querySelector('#planCard').hidden");assert 'Open Notepad' in plan() and 'Center' in plan() and not count('act')
 stop();box(True)
 event('locked');assert not js("document.querySelector('#useLocalDraftModel').checked")
 assert js("document.querySelector('#localDraftPreset').disabled && document.querySelector('#localDraftPreset').value==='compact'")
 assert not count('ask') and not count('chat') and not count('voice') and not count('arm')

 # The full installer uses the local model without checking the Ollama option.
 p.goto((root/'dist/Windows/panel.html').as_uri()+'?bundle')
 wait("!document.querySelector('#bundledPlannerStatus').hidden")
 event('focus')
 submit('Draft a plan to open my calculator then place it in the middle')
 wait("!document.querySelector('#planCard').hidden")
 assert not count('bundledPlan')  # known navigation skips the language model
 stop();submit(ask)
 wait("!document.querySelector('#planCard').hidden")
 assert count('bundledPlan')==1 and 'Snap right' in plan()
 assert not count('localPlan') and not count('act') and not count('ask')
 stop();js("window.modelIds=['notepad','right']");submit(ask)
 wait("document.querySelector('#state').textContent==='No plan'")
 assert not count('act')
 stop();js("delete window.modelIds;window.hold=true");submit(ask)
 wait("typeof window.release==='function'");stop();js("release()");p.wait_for_timeout(60)
 assert js("document.querySelector('#planCard').hidden") and not count('act')
 js("window.hold=false")
 # Implicit voice must not send input to Ollama even if explicitly opted in
 # for prefixed drafts.
 box(True);event('focus');js("document.querySelector('#mic').click()");event('micReady')
 event('heard','Kindly bring up calculator then position it on the right')
 wait("!document.querySelector('#planCard').hidden")
 assert count('bundledPlan')==4 and not count('localPlan') and not count('act')
 b.close()
print('Panel passed: offline plan, bundled model, two explicit local presets, change invalidation, missing model, valid/invalid result, Stop, changed target, lock, no autonomous or remote actions.')
