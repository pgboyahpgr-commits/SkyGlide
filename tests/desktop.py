"""Scripted speech input, real Win32 actions. Only for an ephemeral GitHub-hosted desktop."""
import ctypes as c
import json, math, os, shutil, subprocess, sys, threading, time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

if (os.name!='nt' or os.getenv('RUNNER_ENVIRONMENT')!='github-hosted'
    or os.getenv('GITHUB_WORKFLOW') not in ('Windows desktop walkthrough','Build and check')):
    raise SystemExit('Only run this on a disposable Windows Actions runner.')
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageGrab

work=Path('dist/test').absolute()
evidence=Path('evidence').absolute()
evidence.mkdir(exist_ok=True)
for folder in ['windows','ui']:
    shutil.copytree(folder,work/folder)
# Instrument a throwaway copy. Nothing from this build enters the distribution.
native=work/'windows/host.cpp'
# Exercise WinHTTP and the real WebView bridge without credentials. Only
# accept a fixed text fixture. Deliberately split a UTF-8 character on the wire.
class Reply(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path!='/api/chat' or self.rfile.read(int(self.headers['Content-Length']))!=b'{"stream":true}':
            self.send_error(400)
            return
        self.send_response(200)
        self.send_header('Content-Type','application/x-ndjson')
        self.end_headers()
        for part,done in [('Hello తెలుగు',False),(' world',True)]:
            line=(json.dumps(dict(message=dict(content=part),done=done),ensure_ascii=False)+'\n').encode()
            split=line.find('త'.encode())+1
            self.wfile.write(line[:split])
            self.wfile.flush()
            time.sleep(.04)
            self.wfile.write(line[split:])
            self.wfile.flush()
            if not done:time.sleep(.7)
fixture=HTTPServer(('127.0.0.1',0),Reply)
source=native.read_text(encoding='utf-8').replace('local?11434:443',f'local?{fixture.server_port}:443')
native.write_text(source.replace('if(locked&&op!="stop"',r'''
 if(op=="writingProof"){
  POINT p{};LASTINPUTINFO input{sizeof input};
  if(!GetCursorPos(&p)||!GetLastInputInfo(&input)){bad("No input sample");return;}
  done("["+to_string(p.x)+","+to_string(p.y)+","+to_string(input.dwTime)+"]");return;
 }
 if(op=="dockProof"){
  static POINT parked{};static HWND owner{};
  RECT r;
  if(!IsWindowVisible(dock)||!GetClientRect(dock,&r)||!listening||!dockCanStop()){
    bad("Expected a visible listening compact controller");return;
  }
  if(arg=="saved"){
   done(GetFileAttributesW(L"dock-hover.png")!=INVALID_FILE_ATTRIBUTES?"true":"false");return;
  }
  if(arg=="enter"){
   owner=GetForegroundWindow();GetCursorPos(&parked);
   POINT pt{LONG(r.right*26/dockWidth),r.bottom/2},screen=pt;
   ClientToScreen(dock,&screen);SetCursorPos(screen.x,screen.y);
   int before=micEpoch.load();
   SendMessageW(dock,WM_MOUSEMOVE,0,MAKELPARAM(pt.x,pt.y));
   RECT after;GetClientRect(dock,&after);
   bool ok=EqualRect(&after,&r)&&GetForegroundWindow()==owner&&owner!=dock&&
    dockHot==DockPart::Mic&&wstring(dockHint())==L"Mute mic"&&before==micEpoch.load()&&
    dockPartAt(dock,MAKELPARAM(r.right-6,r.bottom/2))==DockPart::Action&&
    SendMessageW(dock,WM_MOUSEACTIVATE,0,0)==MA_NOACTIVATE;
   done(ok?"true":"false");return;
  }
  SetCursorPos(parked.x,parked.y);SendMessageW(dock,WM_MOUSELEAVE,0,0);
  done(dockHot==DockPart::None&&listening&&GetForegroundWindow()==owner?"true":"false");return;
 }
 if(op=="hoverFixture"){
  RECT box{};
  if(!region(target,box)){bad("No fixture window");return;}
  SetCursorPos(box.left+(box.right-box.left)*(arg=="left"?1:3)/4,box.top+(box.bottom-box.top)/2);
  done("true");return;
 }
 if(op=="visualProof"){
  MeterSpring stepped,direct;
  stepped.target(.8f,100);direct.target(.8f,100);
  for(int i=1;i<=6;i++)stepped.advance(100+i*16);
  direct.advance(196);
  if(abs(stepped.level-direct.level)>.0001f||direct.level<.4f||direct.level>.6f){
    bad("Frame cadence affected the microphone meter");return;
  }
  direct.target(0,196);
  if(direct.advance(1000)||direct.level!=0){bad("Meter did not settle");return;}
  Speech::VoiceGate gate;
  for(int i=0;i<100;i++)if(gate.start(32)){bad("Silence triggered speech");return;}
  if(!gate.start(200)||!gate.voiced(110)||gate.voiced(28)){bad("Quiet speech gate");return;}
  int levels[108]{};VisualSample scene;
  bool ok=scene.update(levels)==0;
  for(int j=24;j<36;j++)levels[j]=10;
  ok=ok&&scene.update(levels)==0&&scene.update(levels)==4&&scene.update(levels)==0;
  ok=ok&&interruption("  Stop listening.")&&interruption("Wait, snap right")&&interruption("ఆగు")&&
     interruption("रुको")&&!interruption("type stop")&&!interruption("stopwatch");
  done(ok?"true":"false");return;
 }
 if(op=="noteLayout"){
  static RECT original{};
  if(!appMatches(target,"chrome")||title(target).find("Atlas")!=0){bad("Expected synthetic gallery");return;}
  if(arg=="verify"){
   RECT box{};
   bool ok=region(target,box)&&Ink::items.size()==2;
   for(auto& item:Ink::items)ok=ok&&item.card.left>box.right;
   done(ok?"true":"false");return;
  }
  if(arg=="small")GetWindowRect(target,&original);
  RECT rect=original;
  if(arg=="small"){
   rect.left=12;rect.right=GetSystemMetrics(SM_CXSCREEN)-385;
  }
  done(SetWindowPos(target,nullptr,rect.left,rect.top,rect.right-rect.left,rect.bottom-rect.top,
                    SWP_NOZORDER|SWP_NOACTIVATE)?"true":"false");return;
 }
 if(op=="hintProof"){
  POINT p{};RECT box{};
  if(!region(target,box)||!hints.find(L"Details",box,p)){done("false");return;}
  auto duplicate=hints,stale=hints;
  duplicate.positions.emplace_back(hash<wstring>{}(L"details"),p);
  stale.sampled-=1500;
  done(!duplicate.find(L"Details",box,p)&&!stale.find(L"Details",box,p)?"true":"false");return;
 }
 if(op=="previewProof"){done(speechPreview&&IsWindowVisible(marker)?"true":"false");return;}
 if(op=="priceProof"){
  bool ok=Ink::items.size()==1&&Ink::items[0].fixedPrice&&Ink::items[0].text==L"Lowest labeled: INR 499";
  if(ok){
   const auto& item=Ink::items[0];const auto& p=item.pointer;const auto& layer=Ink::layers[0];
   const int x=int(round(p.x-19*p.dx*Ink::scale))-item.tile.left;
   const int y=int(round(p.y-19*p.dy*Ink::scale))-item.tile.top;
   const POINT tip{LONG(round(p.x)),LONG(round(p.y))};
   ok=(p.dx||p.dy)&&!PtInRect(&item.freezeAt,tip)&&IsWindowVisible(layer.hwnd)&&
      GetPixel(layer.dc,x,y)==Ink::guideFill(Ink::guideHighContrast())&&
      GetForegroundWindow()==bound&&SendMessageW(layer.hwnd,WM_NCHITTEST,0,0)==HTTRANSPARENT;
  }
  done(ok?"true":"false");return;
 }
 if(op=="inkProof"){
  POINT p{};GetCursorPos(&p);
  RECT pos{};GetWindowRect(Ink::plane.hwnd,&pos);
  int visible=0;
  for(auto& layer:Ink::layers)if(IsWindowVisible(layer.hwnd))visible++;
  done("["+to_string(p.x)+","+to_string(p.y)+","+to_string(visible)+","+
       to_string(Ink::completed)+","+to_string(IsWindowVisible(Ink::plane.hwnd)?1:0)+","+to_string(pos.left)+"]");return;
 }
 if(op=="fixture"){
   lock_guard<mutex> lock(prefsMutex);prefs=Prefs{};
   if(arg=="on")prefs.provider="local";
   done("true");return;
 }
 if(op=="trace"){
   FILE* f=fopen("timeline.log","a");
   // GetTickCount64 alone quantizes short operations into ~16 ms buckets.
   static const auto start=[](){LARGE_INTEGER n;QueryPerformanceCounter(&n);return n.QuadPart;}();
   static const auto base=GetTickCount64();
   LARGE_INTEGER n,hz;QueryPerformanceCounter(&n);QueryPerformanceFrequency(&hz);
   auto ms=base+((n.QuadPart-start)*1000+hz.QuadPart/2)/hz.QuadPart;
   if(f){fprintf(f,"%llu\t%s\n",(unsigned long long)ms,arg.c_str());fclose(f);}
   done("true");return;
 }
 if(op=="mic"&&arg=="on"&&!locked){listening=true;event("micReady");done("true");return;}
 if(locked&&op!="stop"''',1),encoding='utf-8')
# Point the browser launch at a test client. The URL stays in the
# temporary build folder, never in the log or the uploaded evidence.
settings=work/'windows/settings.h'
settings.write_text(settings.read_text(encoding='utf-8').replace(
 'bool ok=(INT_PTR)ShellExecuteW(bar,L"open",url.c_str(),nullptr,nullptr,SW_SHOWNORMAL)>32;',
 'FILE* f=fopen("../dist/test/private-url","wb"); bool ok=f!=nullptr; if(f){fputs(utf(url).c_str(),f);fclose(f);}'
),encoding='utf-8')
panel=work/'ui/app.js'
script=panel.read_text(encoding='utf-8').replace("partial='';$('state')","call('trace',state+' | '+msg);partial='';$('state')")
script=script.replace("await call('act',...p.args)","await call('act',...p.args);await call('trace','SENT '+p.desc)")
demo="""
async function walkthrough(){
 await call('trace','ready')
 // The welcome panel sits over the fixture on a fresh Windows profile.
 // Exercise the same local and compact controls a user would choose first.
 for(let i=0;i<100&&$('arrival').hidden;i++)await wait(100)
 if($('arrival').hidden||listening)throw Error('Expected a muted welcome panel')
 $('useLocal').click()
 if($('main').hidden||listening)throw Error('Local mode did not open muted')
 $('collapse').click()
 if(!compact||!dockEnabled)throw Error('Compact controller did not open')
 await call('trace','LOCAL START VERIFIED')
 await wait(1800)
 const sample=JSON.stringify({name:'fixture',steps:['Open Notepad']})
 if(!await call('savePersonal',sample)||await call('personal')!==sample)throw Error('Personal store round trip')
 await call('trace','Personal store ready')
 if(!await call('savePersonal','')||await call('personal'))throw Error('Personal store removal')
 // Use only the synthetic test gallery. Decode the returned JPEG inside
 // the disposable WebView so no raw screenshot enters a trace message.
 const frame=await call('look','image','top')
 const img=new Image()
 img.src='data:image/jpeg;base64,'+frame.image
 await img.decode()
 const canvas=document.createElement('canvas')
 const ctx=canvas.getContext('2d')
 ctx.drawImage(img,0,0,100,100)
 const [r,g,b]=ctx.getImageData(50,10,1,1).data
 if(Math.abs(r-21)>6||Math.abs(g-29)>6||Math.abs(b-41)>6)throw Error('Mask absent')
 await call('trace','Top mask verified')
 await call('fixture','on')
 const selected=await call('candidate')
 await call('watch','live',selected.title,selected.id,'local')
 const viewOnly=await call('look','live','','local')
 if(!viewOnly.image||viewOnly.windowId!==selected.id)throw Error('Window grant failed')
 await call('watch','off')
 let denied=false
 try{await call('look','live','','local')}catch{denied=true}
 if(!denied)throw Error('Window grant survived revocation')
 await call('trace','Window grant revoked')
 if(!await call('visualProof'))throw Error('Local change and interruption checks failed')
 await call('watch','live',selected.title,selected.id,'local','changes','top')
 let mismatched=false
 try{await call('look','changes','left','local')}catch{mismatched=true}
 if(!mismatched)throw Error('Auto mask mismatch accepted')
 await call('look','changes','top','local')
 let cooldown=false
 try{await call('look','changes','top','local')}catch{cooldown=true}
 if(!cooldown)throw Error('Automatic image cooldown missing')
 await call('watch','off')
 await call('trace','VISUAL GUARDS VERIFIED')
 await call('watch','read',selected.title,selected.id)
 for(let i=0;i<36&&!(await call('inkProof'))[2];i++)await wait(150)
 if(!(await call('inkProof'))[2])throw Error('Missing accessible text excerpts')
 let protectedRead=false
 try{await call('look','image')}catch{protectedRead=true}
 if(!protectedRead)throw Error('Capture while reading')
 await call('watch','off')
 if((await call('inkProof'))[2])throw Error('Reading overlay survived revocation')
 await call('trace','READING VERIFIED')
 const priceBefore=await call('writingProof')
 const numPrices=await call('lowestPrice')
 if(numPrices!==2||!await call('priceProof'))throw Error('Wrong price comparison or missing read-only assistant pointer')
 const priceAfter=await call('writingProof')
 if(priceBefore.join()!==priceAfter.join())throw Error('Price guide sent physical input')
 await call('stop')
 if((await call('inkProof'))[2])throw Error('Price guide survived Stop')
 await call('trace','PRICE GUIDE VERIFIED')
 stream={g:gen,started:performance.now(),read:Engine.replyStream(true)}
 const wire=await call('chat','local','',JSON.stringify({stream:true}),String(gen))
 if(stream.started||Engine.replyStream(true)(wire,true)!=='Hello తెలుగు world')throw Error('Incomplete WinHTTP stream')
 stream=null
 await call('fixture','off')
 await call('trace','Stream verified')
 await call('stop')
 // Hosted desktops often request reduced motion. Exercise both settings
 // explicitly in this fixture, then restore the original preference.
 const initialMotion=quietMotion
 quietMotion=false
 $('mic').click()
 await wait(1250)
 const wasCompact=compact
 compact=true;view('main');draw()
 await wait(350)
 if(!await call('dockProof','enter'))throw Error('Hover changed focus, microphone or Stop geometry')
 await call('trace','DOCK HOVER VISIBLE')
 for(let i=0;i<60&&!await call('dockProof','saved');i++)await wait(100)
 if(!await call('dockProof','saved')||!await call('dockProof','leave'))
  throw Error('Native hover screenshot or mouse leave failed')
 await call('trace','DOCK HOVER VERIFIED')
 if(!wasCompact){compact=false;view('main');draw();await wait(250)}
 await call('hoverFixture','left')
 await wait(650)
 const left=await call('inkProof')
 await call('hoverFixture','right')
 await wait(650)
 const before=await call('inkProof')
 if(!left[4]||!before[4]||before[5]-left[5]<100||Math.abs(before[5]-before[0])>100)
  throw Error('Joy did not follow the pointer '+JSON.stringify([left,before]))
 await call('trace','HOVER VERIFIED')
 signal('partial','Circle number twenty three')
 await wait(550)
 if(!await call('previewProof'))throw Error('Missing read-only speech preview')
 signal('partial','Circle number twenty three and')
 await wait(150)
 if(await call('previewProof'))throw Error('Stale partial still visible')
 await call('trace','PREVIEW VERIFIED')
 if(await call('preview','named','details','circle'))throw Error('Preview without a grant')
 candidate=await call('candidate')
 await beginWatch(false)
 for(let tries=0;tries<40&&!await call('hintProof');tries++)await wait(100)
 if(!await call('hintProof'))throw Error('Missing or ambiguous button hints')
 signal('partial','Circle Details')
 await wait(420)
 if(!await call('previewProof'))throw Error('Missing spoken button preview')
 const stationary=await call('inkProof')
 if(before[0]!==stationary[0]||before[1]!==stationary[1])throw Error('Preview moved mouse')
 watchOff()
 await wait(100)
 if(await call('previewProof')||await call('preview','named','details','circle'))
  throw Error('Named preview survived revocation')
 await call('trace','NAMED PREVIEW VERIFIED')
 await call('trace','INK START')
 await submit('Write Warm sky at number 23 and write Cool shadows at number 28 and underline number 45',true)
 await wait(1250)
 const during=await call('inkProof')
 if(during[2]<1||during[3]>=3)throw Error('Missing staged ink animation '+JSON.stringify(during))
 await call('trace','INK IN PROGRESS')
 await wait(2500)
 const after=await call('inkProof')
 if(before[0]!==after[0]||before[1]!==after[1]||after[2]!==3||after[3]!==3||after[4]!==1)
  throw Error('Ink layers or pointer changed '+JSON.stringify([before,after]))
 await call('trace','INK VISIBLE')
 await wait(1300)
 await submit('Clear annotations',true)
 if((await call('inkProof'))[2]!==0)throw Error('Ink survived clear')
 await call('trace','INK CLEAR')
 await wait(450)
 quietMotion=true;draw()
 await submit('Write Check units here',true)
 if((await call('inkProof'))[3]!==1)throw Error('Reduced motion did not paint immediately')
 await submit('Clear annotations',true)
 await call('trace','REDUCED MOTION VERIFIED')
 quietMotion=false;draw()
 if(!await call('noteLayout','small'))throw Error('Could not size the gallery')
 await wait(600)
 await call('trace','NOTES START')
 await submit('Note Vesper — Warm light above the ridge. Try this one for the cover.; Tide — A cooler palette for the second spread.',true)
 await wait(2700)
 const notes=await call('inkProof')
 if(notes[2]!==2||notes[3]!==2||notes[0]!==before[0]||notes[1]!==before[1])throw Error('Missing side notes')
 if(!await call('noteLayout','verify'))throw Error('Side notes cover the gallery')
 await call('trace','NOTES VISIBLE')
 await wait(1000)
 await submit('Clear notes',true)
 if((await call('inkProof'))[2])throw Error('Stale side notes')
 await call('trace','NOTES CLEAR')
 if(!await call('noteLayout','restore'))throw Error('Could not restore the gallery')
 await wait(650)
 await submit('Activate button Details',true)
 if(!pending||pending.code||pending.voiceOK||pending.args[5]!=='invoke')throw Error('Manual activation required')
 await wait(500)
 await approve()
 await wait(600)
 const activated=await call('inkProof')
 if(activated[0]!==before[0]||activated[1]!==before[1]||
    !(await call('look','buttons')).labels.some(([label])=>label==='Details open'))throw Error('Invoke result not verified')
 await call('trace','INVOKE VERIFIED')
 let wrongEditor=false
 try{await call('notepadReview','Test fixture must not accept dictation')}catch{wrongEditor=true}
 if(!wrongEditor)throw Error('Dictation review accepted a non-Notepad process')
 quietMotion=true;draw()
 const inputBefore=await call('writingProof')
 await submit('Write on screen: Verified without keyboard input.',true)
 if($('state').textContent!=='On screen'||(await call('inkProof'))[2]!==1)throw Error('Screen writing did not appear')
 if(JSON.stringify(await call('writingProof'))!==JSON.stringify(inputBefore))throw Error('Screen writing touched the pointer or input')
 await submit('Clear screen writing',true)
 if((await call('inkProof'))[2])throw Error('Writing survived the clear request')
 await call('trace','LOCAL WRITING AND APP GUARD VERIFIED')
 quietMotion=initialMotion;draw()
 for(let [phrase,ms,hold] of [
 ['Snap right',1050,2000],
 ['Open Pictures, then snap left',2250,4350],
 ['Large icons',1200,1900],
 ['Switch to Atlas',1450,1700],
 ['Maximize',1050,1800],
 ['Scroll down',1000,3250],
 ['Show buttons',1100,3000],
 ['Show grid',980,2100],
 ['Point to number 33',1520,2450],
 ['Click that',950,2400],
 ['Show desktop',1050,2100],
 ['Restore windows',1350,2000],
 ['Center this window',1400,1900],
 ['Stop listening',1100,1400]]){
 if(!compact){compact=true;view('main')}
 await call('trace','CMD '+ms+' '+phrase)
 const words=phrase.split(' '),start=performance.now()
 while(performance.now()-start<ms){
 signal('partial',words.slice(0,1+Math.floor((performance.now()-start)*words.length/ms)).join(' '))
 signal('level',30+45*Math.abs(Math.sin(performance.now()/130)))
 await wait(70)
 }
 await call('trace','FINAL '+phrase)
 signal('heard',phrase)
 await wait(hold)
 if(phrase==='Open Pictures, then snap left'){
  // Wait for Explorer's list view, including cold starts on hosted desktops.
  const deadline=performance.now()+12000
  let ready=false
  while(performance.now()<deadline){
   if(!busy&&await call('folderTitle')){
    try{
     const folder=await call('look','labels')
     if(folder.labels.some(([name])=>/^(Vesper|Dawn|Lilac|Luna|Tide)([.]jpg)?$/i.test(name))){
      ready=true;break
     }
    }catch{}
   }
   await wait(250)
  }
  if(!ready)throw Error('Explorer did not finish loading the gallery')
  await call('trace','EXPLORER READY')
 }
 if(phrase==='Large icons'){
  const foreground=await call('folderTitle')
  if(!foreground)throw Error('Expected Explorer in foreground')
  const cursor=await call('inkProof')
  for(const command of ['Move Atlas to the center in background','Undo background move']){
   await submit(command,false)
   if(!pending||pending.a.kind!=='background'||pending.code||pending.voiceOK)throw Error('Missing move review')
   await approve()
   if($('state').textContent!=='Verified')throw Error('Placement failed for '+command)
   if(foreground!==await call('folderTitle'))throw Error('Window move changed focus')
  }
  await submit('Scroll Skylark Reader down in background',false)
  if(!pending?.scroll)throw Error('Missing background scroll review: '+$('message').textContent)
  await approve()
  if($('state').textContent!=='Verified'||foreground!==await call('folderTitle'))throw Error('Background scroll failed: '+$('message').textContent)
  await call('trace','BACKGROUND SCROLL VERIFIED')
  const now=await call('inkProof')
  if(now[0]!==cursor[0]||now[1]!==cursor[1])throw Error('Window move changed mouse')
  await call('trace','BACKGROUND UNDO VERIFIED')
 }
 if(phrase==='Show buttons'){
   const pos=buttonMap?.labels.findIndex(([name])=>name==='Luna')??-1
   if(pos>=0){
     await call('trace','AIM Point to button '+(pos+1))
     signal('heard','Point to button '+(pos+1))
     await wait(2300)
   }
 }
 if(phrase==='Click that' && pending?.code && pending.a.kind==='click' && pending.a.x===250 && current.startsWith('Atlas')){
   const confirm=pending.code
   await call('trace','CMD 1550 '+confirm)
   await wait(1550)
   signal('heard',confirm)
   await wait(1950)
   if(!pending){compact=true;view('main')}
   await wait(1400)
 }
 }
 // The microphone is now muted. Exercise a typed plan on the real
 // foreground fixture, with the same human-review entry points as the UI.
 await submit('Walk me through snap left then center')
 if(!pending||pending.a.value!=='snap left'||queue.length!==1)throw Error('Missing reviewed plan')
 const old=pending.args[0]
 await replaceStep('snap right')
 if(!pending||pending.args[0]===old||pending.a.value!=='snap right')throw Error('Old review survived correction')
 await approve()
 if(!pending||pending.a.value!=='center'||stepsDone!==1)throw Error('Second step not separately reviewed')
 await approve()
 if($('state').textContent!=='Plan complete'||pending||reviewPlan)throw Error('Unverified end of reviewed plan')
 await call('trace','REVIEWED PLAN VERIFIED')
 await call('preferences')
 await call('trace','finished')
}
walkthrough().catch(async err=>{await call('trace','FAILED '+String(err));await call('trace','finished')})
"""
anchor="const loadedPersonal=call('personal')"
assert script.count(anchor)==1, 'Walkthrough bootstrap missing'
panel.write_text(script.replace(anchor,demo+"\n"+anchor),encoding='utf-8')
subprocess.run([sys.executable,'windows/build.py'],cwd=work,check=True)
user=c.windll.user32
user.SetProcessDPIAware()
clock=c.windll.kernel32.GetTickCount64
clock.restype=c.c_ulonglong
w,h=user.GetSystemMetrics(0),user.GetSystemMetrics(1)
print('Display',w,h)
assert w>=800 and h>=600
# Synthetic local photo collection, generated for this test.
pics=Path.home()/'Pictures'
pics.mkdir(exist_ok=True)
colors=[('#4d6b9a','#ffb688','#fff5cc','#a75c54','#592f4a','#231e39'),
 ('#013f58','#93e3d8','#fffece','#398985','#155068','#091d31'),
 ('#483378','#fc9ead','#ffe3ac','#bd6287','#743d7a','#332953'),
 ('#334777','#fac688','#fff7ce','#ba745c','#8a4953','#342839')]
tiles=''
for i,name in enumerate(['Vesper','Tide','Luna','Rust','Dawn','Sound','Lilac','Mesa']):
    a,b,s,*mountains=colors[i%4]
    im=Image.new('RGB',(1440,900))
    draw=ImageDraw.Draw(im)
    for y in range(900):
        t=min(y/640,1)
        draw.line((0,y,1440,y),fill=tuple(round(int(a[j:j+2],16)*(1-t)+int(b[j:j+2],16)*t) for j in (1,3,5)))
    draw.ellipse((820-67*i,230,1080-67*i,490),fill=s)
    for n,color in enumerate(mountains):
        points=[]
        for x in range(1441):
            y=490+n*116+82*math.sin(x/224+n+i)+34*math.cos(x/71+n)+7*math.sin(x/19+i)+3*math.sin(x/4)
            points.append((x,y))
        draw.polygon([(0,900),*points,(1440,900)],fill=color)
    im.save(pics/(name+'.jpg'),quality=95)
    if i==1:
        wallpaper=str(work/'wall.bmp')
        im.save(wallpaper)
        user.SystemParametersInfoW(20,0,wallpaper,3)
    tiles+=f'<article><img role="button" tabindex="0" aria-label="{name}" src="{(pics/(name+".jpg")).as_uri()}"><p>{name}<small>0{i+1}</small></p></article>'
page=work/'Atlas.html'
page.write_text('''<!doctype html><meta charset=utf-8><title>Atlas</title><style>
body{background:#faf9f6;color:#212121;font:16px "Segoe UI";margin:5%}header,p{display:flex;align-items:center;justify-content:space-between}header{border-bottom:1px solid #ccc;padding-bottom:16px;font-weight:700;letter-spacing:3px}
h1{font:normal clamp(36px,6vw,76px) Georgia;margin:22px 0}
section{display:grid;grid-template-columns:repeat(2,1fr);gap:20px}img{width:100%;border-radius:12px}small{font:12px Consolas;letter-spacing:1px;color:#646464}p{margin:8px 0 16px}
</style><header>ATLAS <small>FIELD COLLECTION &nbsp; / &nbsp; 08</small> <small style="letter-spacing:0">Price: INR 899</small><small style="letter-spacing:0">Price: INR 499</small><span hidden>Price: INR 1</span> <button style="border:0;padding:6px 12px;border-radius:12px;background:#e2ecec;color:#284449" onclick="this.innerText='Details open'">Details</button></header><p><small style="text-decoration:line-through">Price: INR 2</small><s>Price: INR 3</s><small>Delivery price: INR 4</small></p><h1>Landscapes</h1><section>'''+tiles+'''</section><script>
for(const photo of document.images)photo.onclick=()=>{
  const name=photo.parentNode.querySelector("p").firstChild.textContent;
  document.title="Atlas - "+name;
  document.body.innerHTML='<div style="position:fixed;inset:0;background:linear-gradient(0deg,#080719ad,transparent 60%),url('+photo.src+') center/cover;color:white;display:flex;align-items:flex-end"><div style="padding:8%"><b style="letter-spacing:4px">ATLAS &nbsp; / &nbsp; FIELD COLLECTION</b><h1 style="font-size:92px;margin-bottom:0">'+name+'</h1></div></div>';
}
</script>''',encoding='utf-8')
# Clear pre-existing windows from the hosted test desktop before capture.
@c.WINFUNCTYPE(c.c_int,c.c_void_p,c.c_void_p)
def clear_test_desktop(hwnd,_):
    handle=c.c_void_p(hwnd)
    cls=c.create_unicode_buffer(140)
    user.GetClassNameW(handle,cls,len(cls))
    if (user.IsWindowVisible(handle) and user.GetWindowTextLengthW(handle)>0 and
        cls.value not in ('Progman','WorkerW','Shell_TrayWnd','Shell_SecondaryTrayWnd')):
        user.ShowWindowAsync(handle,6)
    return 1
user.EnumWindows(clear_test_desktop,0)
time.sleep(1)
# Exercise a real WPF ScrollPattern provider in a separate process. Its own
# ScrollChanged event is independent evidence of movement on the host.
scroll_script=work/'scroll.ps1'
scroll_script.write_text(r"""
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName PresentationFramework
$window = New-Object System.Windows.Window
$window.Title = 'Skylark Reader'
$window.WindowStartupLocation = 'Manual'
$window.Left=110
$window.Top=160
$window.Width=320
$window.Height=250
$window.ShowInTaskbar=$true
$view = New-Object System.Windows.Controls.ScrollViewer
$body = New-Object System.Windows.Controls.TextBlock
$body.Text = (1..300 | ForEach-Object { "Section $_" }) -join [Environment]::NewLine
$view.Content=$body
$window.Content=$view
$proofFile=Join-Path $PSScriptRoot 'scrolled.txt'
$view.Add_ScrollChanged({
    if ($view.VerticalOffset -gt 0) {
        [IO.File]::WriteAllText($proofFile, "moved")
    }
})
$window.Add_ContentRendered({[IO.File]::WriteAllText("$PSScriptRoot/ready.txt","ready")})
$window.ShowDialog() | Out-Null
""",encoding='utf-8')
reader=subprocess.Popen(['powershell.exe','-NoProfile','-STA','-File',str(scroll_script)])
for _ in range(250):
    if (work/'ready.txt').exists():break
    if reader.poll() is not None:raise RuntimeError("Reader exited")
    time.sleep(.1)
else:raise RuntimeError("Reader did not open")
chrome=next(Path(os.environ[d])/'Google/Chrome/Application/chrome.exe' for d in ['ProgramFiles','ProgramFiles(x86)'] if (Path(os.environ[d])/'Google/Chrome/Application/chrome.exe').exists())
browser=subprocess.Popen([chrome,'--no-first-run','--no-default-browser-check','--disable-search-engine-choice-screen','--user-data-dir='+str(work/'profile'),'--force-renderer-accessibility','--window-position=60,95',f'--window-size={w-120},{h-160}','--app='+page.as_uri()])
# Both Chrome and WebView2 may take longer on a cold runner.
for _ in range(600):
    title=c.create_unicode_buffer(200)
    user.GetWindowTextW(user.GetForegroundWindow(),title,len(title))
    if title.value.startswith("Atlas"):break
    time.sleep(.1)
else:
    raise RuntimeError("The gallery did not reach the foreground")
time.sleep(2)
user.SetCursorPos(20,h-90)
out=work/'dist/Windows'
timeline=evidence/'timeline.log'
threading.Thread(target=fixture.serve_forever,daemon=True).start()
app=subprocess.Popen([out/'SkyGlide.exe'],cwd=evidence)
for _ in range(600):
    if timeline.exists() or app.poll() is not None:break
    time.sleep(.1)
print('App status',app.poll())
ImageGrab.grab(include_layered_windows=True).save(evidence/'start.jpg',quality=90)
assert timeline.exists(),'Missing WebView startup event'
ff=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{w}x{h}','-framerate','20','-i','-','-an','-c:v','libx264','-preset','ultrafast','-crf','17','-pix_fmt','yuv420p',str(evidence/'capture.mp4')],stdin=subprocess.PIPE)
start=clock()
(evidence/'epoch.txt').write_text(str(start))
def check_companion():
    import json,http.client,urllib.parse
    private=work/'private-url'
    url=urllib.parse.urlsplit(private.read_text())
    private.unlink()
    assert url.hostname=='127.0.0.1' and url.fragment
    def post(body,origin=None,token=None):
        conn=http.client.HTTPConnection(url.hostname,url.port,timeout=8)
        try:
            conn.request('POST','/settings',body=body,headers={'Origin':origin or 'http://'+url.netloc,'X-Glide':token or url.fragment})
            response=conn.getresponse()
            data=response.read()
            if response.status==403:
                assert not data and response.getheader("Cache-Control")=="no-store"
                return None
            assert response.status==200
            return json.loads(data)
        finally:
            conn.close()
    assert post('read',token='invalid') is None
    assert post('read',origin='https://example.org') is None
    assert post('save|basic||010000||keep',origin='https://example.org') is None
    assert post('read')['provider']=='basic'
    assert post('save|basic||000001')=='Invalid settings.'
    assert post('save|basic||000001||keep|extra')=='Invalid settings.'
    assert post('read')['flags']=='000000'
    health=post('health')
    assert health['automation'] and health['dock'] and len(health['keys'])==4
    assert 'Offline' in post('test|basic||000000||keep')
    assert isinstance(post('act|click|33'),str)
    checked=post('save|cloud|test-model|000001|dummy-token|keep')
    assert checked['hasKey'] and 'dummy-token' not in str(post('read'))
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\GlideCue') as key:
        data=winreg.QueryValueEx(key,'Settings')[0]
        assert data and b'dummy-token' not in data
    assert post('save|gemini|gemini-test|000000||keep')=='Enter a Gemini API key.'
    assert post('read')['provider']=='cloud'
    assert post('save|claude|claude-test|000000||keep')=='Enter a Claude API key.'
    assert post('save|studio|local-model|000000||keep')['hasKey'] is False
    assert post('hardware')['model'] in ('qwen2.5vl:3b','qwen2.5vl:7b')
    assert post('save|gemini|gemini-test|000100|other-key|keep')['flags']=='000000'
    assert post('save|cloud|test-model|000000||keep')=='Enter an OpenAI API key.'
    assert not post('save|basic||000000||keep')['hasKey']
    print('PASS local settings isolation, API key encryption and removal')
frame=0
ink_visible=False
ring_visible=False
native_visible=False
snapped=False
try:
    while clock()-start<120000:
        image=ImageGrab.grab(include_layered_windows=True).convert('RGB')
        if not (evidence/'dock-hover.png').exists() and 'DOCK HOVER VISIBLE' in timeline.read_text(encoding='utf-8'):
            hwnd=user.FindWindowW("GlideCueBar",None)
            rect=(c.c_long*4)()
            assert hwnd and user.IsWindowVisible(hwnd) and user.GetWindowRect(hwnd,c.byref(rect))
            tile=ImageGrab.grab(bbox=tuple(rect),include_layered_windows=True).convert('RGB')
            # This is an actual Windows composited frame, not a design reconstruction.
            assert tile.width>tile.height*3 and len(tile.getcolors(tile.width*tile.height))>15
            tile.save(evidence/'dock-hover.png')
        if ink_visible and not (evidence/'notes.png').exists():
            trace=timeline.read_text(encoding='utf-8')
            if 'NOTES VISIBLE' in trace and 'NOTES CLEAR' not in trace:image.save(evidence/'notes.png')
        if not ink_visible:
            trace=timeline.read_text(encoding='utf-8')
            if 'INK VISIBLE' in trace and 'INK CLEAR' not in trace:
                # A real frame must contain the ink strokes in both halves.
                # Test the blue pen and mint index dots, not only HWND state.
                def drawn(tile):
                    pixels=list(tile.getdata())
                    blue=sum(1 for r,g,b in pixels if r<55 and 110<g<140 and b>243)
                    mint=sum(1 for r,g,b in pixels if 100<r<128 and g>245 and 199<b<226)
                    return blue>65 and mint>100
                ink_visible=all(drawn(image.crop((x,0,x+w//2,h))) for x in (0,w//2))
                if ink_visible:image.save(evidence/'ink.png')
        if not ring_visible and 'Guide | Point to cell 33' in timeline.read_text(encoding='utf-8'):
            x,y=w//4,int((h-48)*.583)
            ring_visible=sum(1 for r,g,b in image.crop((x-48,y-70,x+48,y+70)).getdata() if r<45 and 106<g<140 and b>240)>90
        if not snapped:
            active=user.GetForegroundWindow()
            kind=c.create_unicode_buffer(120)
            user.GetClassNameW(active,kind,120)
            if kind.value=='CabinetWClass':
                rect=(c.c_long*4)()
                if user.GetWindowRect(active,c.byref(rect)):
                    snapped=abs(rect[0])<35 and abs(rect[2]-w//2)<35
        if not native_visible:
            hwnd=user.FindWindowW("GlideCueBar",None)
            native_visible=bool(hwnd and user.IsWindowVisible(hwnd))
        data=image.tobytes()
        now=clock()
        while frame*50<=now-start:
            ff.stdin.write(data)
            frame+=1
        if frame%20==0:
            trace=timeline.read_text(encoding='utf-8')
            if 'finished' in trace or 'FAILED ' in trace:break
        time.sleep(max(0,(frame*50-(clock()-start))/1000))
finally:
    ff.stdin.close()
    assert ff.wait()==0
    opened=user.FindWindowW(None,"Atlas - Luna") or user.FindWindowW(None,"Atlas - Luna - Google Chrome")
    try:
        if 'FAILED ' in timeline.read_text(encoding='utf-8'):
            raise AssertionError(timeline.read_text(encoding='utf-8'))
        check_companion()
        # Simulate the Windows lock notification in this throwaway process only.
        overlay=user.FindWindowW(None,'SkyGlide')
        assert overlay
        user.PostMessageW(overlay,0x02B1,7,0)
        for _ in range(40):
            if 'Session cleared' in timeline.read_text(encoding='utf-8'):break
            time.sleep(.1)
        else: raise AssertionError('Lock event was not handled')
    finally:
        app.terminate()
    reader.terminate()
    browser.terminate()
    fixture.shutdown()
    fixture.server_close()
log=timeline.read_text(encoding='utf-8')
print(log.encode('ascii','backslashreplace').decode('ascii'))
assert 'REVIEWED PLAN VERIFIED' in log and 'LOCAL WRITING AND APP GUARD VERIFIED' in log
assert 'BACKGROUND SCROLL VERIFIED' in log and (work/'scrolled.txt').read_text()=='moved'
assert 'Stream verified' in log and 'Window grant revoked' in log
assert 'Top mask verified' in log and 'Personal store ready' in log
assert 'Acting | Click the last pointer' in log and opened, 'The image did not open'
assert 'finished' in log and 'Paused |' not in log and 'Stopped | You have control.' not in log.split('Stop listening')[0]
assert (evidence/'notes.png').exists() and 'INVOKE VERIFIED' in log and 'PREVIEW VERIFIED' in log
assert 'PRICE GUIDE VERIFIED' in log, 'Two labeled prices did not produce a cancellable read-only mark'
assert ink_visible and 'INK CLEAR' in log, 'Could not verify the desktop writing'
assert ring_visible, 'Could not verify the guide ring in the desktop recording'
assert 'Buttons · ' in log, 'No controls detected in the accessible gallery'
assert 'Guide | Here’s Luna.' in log, 'The map did not locate the image by number'
assert snapped and 'SENT Snap left' in log, 'Explorer did not reach the left side'
assert native_visible, "The native bar did not appear"
assert 'DOCK HOVER VERIFIED' in log and (evidence/'dock-hover.png').exists()

# Keep the same boundaries as the 0.4 walkthrough. Never time live user data.
import statistics
events=[(int(t),label) for t,label in (line.split('\t',1) for line in log.splitlines())]
timings={}
for command in ('Snap right','Open Pictures','Large icons','Switch to Atlas',
                'Maximize','Scroll down','Show desktop','Restore windows','Center this window'):
    index=next(i for i,(_,label) in enumerate(events) if label=='Working | '+command)
    finish=next(i for i in range(index+1,len(events))
                if events[i][1].startswith(('Listening | ','Next step | ','Working | ')))
    assert sum(label.startswith('SENT ') for _,label in events[index:finish])==1, command
    timings[command]=events[finish][0]-events[index][0]
report={'metric':'Working to Listening or Next step, excluding recognition and rendering',
        'milliseconds':timings,'median_ms':statistics.median(timings.values()),
        'clock':'QPC rounded to milliseconds','p95_ms':sorted(timings.values())[(95*len(timings)+99)//100-1]}
(evidence/'timings.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(report)
