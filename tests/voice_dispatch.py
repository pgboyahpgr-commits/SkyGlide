"""Exercise the shipped document without an account or hardware. No transcript logging."""
from pathlib import Path
import time, os, subprocess, statistics, sys
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
subprocess.run([sys.executable,'windows/build.py','--ui'],cwd=root,check=True)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.getenv('CHROME'))
    p=b.new_page()
    p.set_default_timeout(4000)
    p.add_init_script("""window.trace=[];window.hold=false
    window.hostBridge=async raw=>{
      const [,op,arg,kind,val]=raw.split('|').map(decodeURIComponent)
      if(op==='personal')return JSON.stringify({glide:{ready:true,localMode:true}})
      if(op==='onboarding')return false
      if(op==='look')return {id:1,windowId:'7',pid:8,title:'Example',labels:[['Search',300,400],['Send',400,400]]}
      if(op==='launched')return hold?false:'7:8'
      if(op==='placed')return true
      if(op==='destination')return {id:'7:8',title:window.privateWindow?'Inbox - Outlook':'Atlas'}
      if(op==='act'||op==='mark'||op==='account'||op==='timer')trace.push([op,kind,val,performance.now()])
      return true
    }""")
    p.goto((root/'dist/Windows/panel.html').as_uri())
    p.click('#mic')
    p.evaluate("signal('micReady','')")
    def say(words):
        return p.evaluate("async w=>{const start=performance.now();await signal('heard',w);return performance.now()-start}",words)
    def steps():
        return p.evaluate("trace.filter(x=>x[0]==='act').map(x=>x[2])")
    def wait_steps(count):
        end=time.monotonic()+4
        while len(steps())<count:
            assert time.monotonic()<end,steps()
            p.wait_for_timeout(15)
    def reset():
        p.evaluate("window.trace=[];if(!document.querySelector('#approve').hidden)document.querySelector('#cancel').click()")
    def reviewing():
        return p.is_visible('#approve')
    chain='Open Calculator then snap left then open Notepad then snap right'
    reset()
    say(chain)
    assert steps()==['calculator','snap left','notepad','snap right'] and not reviewing()
    reset()
    samples=[say('scroll down') for i in range(31)]
    print('Final event to completion with fake host, scroll median ms',round(statistics.median(samples),2))
    reset()
    print('Two navigation steps with fake host, ms',round(say('Open Edge then next tab then previous tab'),2))
    reset()
    say("Where's the Search button?")
    marker=p.evaluate("trace.some(x=>x[0]==='mark'&&x[1]==='point')") and not steps()
    reset()
    say('Open Outlook')
    private=reviewing() and not steps()
    reset()
    say('send this email')
    send=reviewing() and not steps()
    reset()
    say(' then '.join(['scroll down']*10))
    long_chain=len(steps())==10
    reset()
    p.evaluate("hold=true;void signal('heard','Open Calculator then snap right then open Notepad then snap right')")
    wait_steps(1)
    say('Wait, do it on the left')
    p.evaluate('hold=false')
    wait_steps(4)
    steer=steps()==['calculator','snap left','notepad','snap right']
    reset()
    p.click("#mic")
    p.evaluate("hold=true")
    p.fill("#command","Open Calculator then snap right then open Notepad then snap right")
    p.press("#command","Enter")
    wait_steps(1)
    p.fill('#command','Wait, do it on the left')
    p.press('#command','Enter')
    p.evaluate('hold=false')
    wait_steps(4)
    assert steps()==['calculator','snap left','notepad','snap right']
    reset()
    p.click("#mic")
    p.evaluate("signal('micReady','')")
    p.evaluate("signal('partial','open calculator')")
    assert not steps()
    say('Open Paint')
    assert steps()==['paint']
    reset()
    p.evaluate("window.privateWindow=true")
    say('switch to Atlas')
    assert reviewing() and not steps()
    reset()
    p.evaluate("window.privateWindow=false")
    for command in ('Open Calculator','Open Notepad','Open Paint','Open Chrome','Open Edge','Open Pictures',
                    'snap left','snap right','center','restore','maximize','minimize','scroll down','scroll up',
                    'next tab','previous tab','new tab','close tab','zoom in','zoom out','volume up','volume down',
                    'close this window','switch to Atlas'):
        reset()
        say(command)
        assert len(steps())==1 and not reviewing(),command
    reset()
    p.evaluate("hold=true;void signal('heard','Open Calculator then snap left')")
    wait_steps(1)
    say('stop')
    p.evaluate('hold=false')
    p.wait_for_timeout(170)
    assert steps()==['calculator']
    print('PASS 24 single voice routes, changed partial, typed steering, target review and stop')
    checks={'mark':marker,'private':private,'send':send,'long chain':long_chain,'steer':steer}
    print(checks)
    b.close()
    assert all(checks.values())
