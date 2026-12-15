(()=>{
'use strict'
const $=id=>document.getElementById(id)
const call=(...args)=>window.hostBridge(['@@TOKEN@@',...args].map(s=>encodeURIComponent(s??'')).join('|'))
const paths={
 mic:'M9 6a3 3 0 0 1 6 0v6a3 3 0 0 1-6 0z M5 11a7 7 0 1 0 14 0 M12 18v4 M9 22h6',
 audio:'M3 9h4l5-4v14l-5-4H3z M16 8q4 4 0 8 M19 5q7 7 0 14',
 mute:'M3 9h4l5-4v14l-5-4H3z M16 10l5 5m0-5-5 5',
 stop:'M6 6h12v12H6z',
 historyBtn:'M3 4v6h6 M3 10a9 9 0 1 1 1 7M12 7v5l4 2',
 prefs:'M3 7h6m4 0h8 M3 17h10m4 0h4 M9 7a2 2 0 1 0 4 0 2 2 0 1 0-4 0 M13 17a2 2 0 1 0 4 0 2 2 0 1 0-4 0',
 collapse:'M6 10l6 6 6-6',expand:'M6 15l6-6 6 6',quit:'M6 6l12 12M18 6 6 18',
 monitor:'M3 4h18v13H3z M12 17v3 M8 20h8',send:'M12 20V4M5 11l7-7 7 7'
}
function icon(id,name=id){$(id).innerHTML='<svg viewBox="0 0 24 24"><path d="'+paths[name]+'"/></svg>'}
for(const id of ['historyBtn','prefs','collapse','quit','expand','monitor'])icon(id)
icon('miniStop','stop')
for(let i=0;i<16;i++){let e=document.createElement('i');e.style.setProperty('--i',i);$('wave').append(e)}
let gen=0,busy=false,pending=null,mode='assist',listening=false,quietUntil=0,compact=false,history=[],timer,drive=false
let current='Active window',config={provider:'basic',model:'',key:'',wake:false,speak:false,neural:false,challenge:false}
function layout(){requestAnimationFrame(()=>call('size',Math.ceil($('shell').getBoundingClientRect().height)))}
new ResizeObserver(layout).observe($('shell'))
function draw(){
 $('shell').classList.toggle('active',listening||busy)
 for(const id of ['mic','miniMic']){icon(id,'mic');$(id).classList.toggle('live',listening)}
 $('audio').classList.toggle('on',config.speak);icon('audio',config.speak?'audio':'mute')
 $('review').hidden=!pending
 icon('send',busy&&!$('text').value?'stop':'send')
 $('send').title=busy&&!$('text').value?'Stop':'Send'
 $('miniText').textContent=$('message').textContent
 $('app').textContent=current||'Active window'
 $('app').title=current
 for(const m of ['guide','assist'])$(m).classList.toggle('on',m===mode)
 layout()
}
function say(note){
 if(!config.speak||!note)return
 quietUntil=Date.now()+Math.max(3500,note.length*100)
 if(config.neural&&config.provider==='cloud'&&config.key){
 const g=gen;quietUntil=Infinity
 call('voice',config.key,JSON.stringify({model:'gpt-4o-mini-tts',input:note.slice(0,1400),voice:'marin',response_format:'wav'})).then(ok=>{
 if(g!==gen||!config.speak)return
 quietUntil=Date.now()+(ok?400:Math.max(4000,note.length*100))
 if(!ok)call('say',note)
 })
 }else call('say',note)
}
function show(state,msg,hint=''){
 $('state').textContent=state;$('message').textContent=msg
 $('message').classList.toggle('long',msg.length>54)
 $('hint').textContent=hint;draw()
}
function view(id){
 for(const name of ['main','settings','archive'])$(name).hidden=name!==id
 $('mini').hidden=!compact;$('full').hidden=compact
 draw()
}
function stop(silent=false){
 clearTimeout(timer);pending=null;drive=false;++gen;busy=false;quietUntil=0;call('stop')
 if(!silent)show('Stopped','You have control.',listening?'Still listening. Say “stop listening” to mute.':'')
}
function finish(state,note,hint=''){
 clearTimeout(timer);pending=null;busy=false;drive=false
 if(history.length)history.at(-1).reply=note
 show(state,note,hint);say(note)
}
function reject(e){finish('Paused',String(e.message||e).slice(0,240),'Try another instruction or change Preferences.')}
function setMic(on){
 listening=on;call('mic',on?'on':'off')
 if(!busy)show(on?'Starting microphone':'Mic off',on?'One moment…':'What should we do?',on?'':'Type a request or tap the microphone.')
 draw()
}
const wait=ms=>new Promise(resolve=>setTimeout(resolve,ms))
async function next(task,steps,g){
 if(gen!==g)return
 if(steps.length>=6)return finish('Paused','Six steps reached.','Check the result before continuing.')
 show(steps.length?'Checking the result':'Working',task,steps.length?'Step '+(steps.length+1):'Looking at the active window…')
 const d=steps.length?null:Engine.direct(task)
 const viaModel=config.provider!=='basic'&&(!d||d.label)
 let a,frame={id:0}
 if(d&&!d.label&&['answer','open'].includes(d.kind))a=Engine.check(d)
 else{
 if(!d&&!viaModel)throw Error('Choose a vision model in Preferences for open-ended requests, or try “Click File”.')
 frame=await call('look',viaModel?'image':d.label?'labels':'basic')
 if(g!==gen)return
 current=frame.title
 if(viaModel){
 show('Thinking',task,config.provider==='local'?'Using Ollama on this PC…':'Using OpenAI vision…')
 let req=Engine.plan(task,frame,history.slice(-4,-1),steps,mode,config.provider,config.model)
 let raw=await call('ask',config.provider,config.key,JSON.stringify(req))
 if(g!==gen)return
 const msg=raw.message?.content??raw.choices?.[0]?.message?.content
 if(!msg)throw Error('No reply from the model. Check that it supports images.')
 a=Engine.check(JSON.parse(msg))
 if(d?.kind==='point'&&!['point','answer'].includes(a.kind))a=Engine.review(a,'guide')
 }else a=d.label?Engine.locate(d,frame.labels):Engine.check(d)
 }
 a=Engine.review(a,mode)
 if(a.kind==='answer')return finish('Reply',a.note||'No further action suggested.')
 const args=[frame.id,a.kind,a.value,a.x,a.y]
 if(a.kind!=='open')await call('mark',...args)
 if(g!==gen)return
 if(a.kind==='point')return finish('Guide',a.note||Engine.describe(a),'The blue ring marks the spot. No input sent.')
 const desc=Engine.describe(a)+(viaModel&&['click','double'].includes(a.kind)?' · '+(a.x/10).toFixed(1)+'%, '+(a.y/10).toFixed(1)+'%':'')
 if(steps.length&&steps.at(-1)===desc&&a.kind!=='scroll')throw Error('That step repeated. Check the window before continuing.')
 const voiceOK=!viaModel&&['scroll','open','key'].includes(a.kind)&&!['enter','paste','undo','backspace'].includes(a.value)
 const manual=/\b(submit|send|buy|pay|publish|remove|delete|install|transfer|sign in|login|password|share|accept|confirm|enter|paste|reset|order|checkout|purchase)\b/i.test([a.value,a.note,task].join(' '))
 const words=['blue','red','green','orange','gold','silver','purple','white','yellow','brown','pink','black']
 const ids=crypto.getRandomValues(new Uint8Array(2))
 const code=config.challenge&&listening&&!voiceOK&&!manual?'glide '+words[ids[0]%words.length]+' '+words[ids[1]%words.length]:''
 pending={a,args,task,steps,g,viaModel,desc,voiceOK,code}
 if(compact){compact=false;view('main')}
 show('Review · '+(steps.length+1),desc,(a.note?a.note.slice(0,140)+' ':'')+(voiceOK&&listening?'Say “Glide approve” or cancel.':code?'Say “'+code+'” to allow once.':'Check the target before allowing this step.'))
 timer=setTimeout(()=>{if(g===gen&&pending){stop(true);show('Expired','That request timed out.','Ask again to refresh the target.')}},30000)
}
async function approve(){
 const p=pending;if(!p||p.g!==gen||mode!=='assist')return
 pending=null;clearTimeout(timer);drive=true;show('Acting',p.desc,'Move the pointer to cancel.');await call('arm');await wait(380)
 if(gen!==p.g)return
 drive=false
 try{
 await call('act',...p.args)
 if(gen!==p.g)return
 if(!p.viaModel)return finish('Input sent',p.desc,'Check the result in your app.')
 show('Checking',p.desc,'Waiting for the screen to settle…')
 await wait(900);await next(p.task,[...p.steps,p.desc],p.g)
 }catch(e){if(gen===p.g)reject(e)}
}
async function submit(text){
 text=text.trim();if(!text)return
 stop(true);const g=gen;busy=true
 $('examples').hidden=true;$('heard').textContent=text;$('text').value=''
 history.push({request:text});history=history.slice(-24);view('main')
 try{await next(text,[],g)}catch(e){if(g===gen)reject(e)}
}
window.signal=(name,data)=>{
 switch(name){
 case 'target':current=data;if((pending&&pending.a.kind!=='open')||drive||(busy&&$('state').textContent==='Thinking'))stop();draw();break
 case 'move':if(drive||(busy&&!pending&&$('state').textContent==='Thinking'))stop();break
 case 'layout':layout();break
 case 'quiet':quietUntil=Date.now()+350;break
 case 'focus':compact=false;view('main');$('text').focus();break
 case 'stop':stop();if(listening){listening=false;call('mic','off');show('Stopped','Microphone off.')}break
 case 'micError':listening=false;reject(data);break
 case 'micReady':if(listening&&!busy)show('Listening','Go ahead.',config.wake?'Start with “Hey Glide”.':'Try “open Notepad” or “scroll down”.');break
 case 'heard':{
 if(!listening)return
 let q=Engine.norm(data)
 if(/^(hey glide |glide )?(stop|cancel|stop listening)$/.test(q)){stop();if(q.endsWith('listening'))setMic(false);return}
 if(Date.now()<quietUntil)return
 if(pending?.code&&q===pending.code){approve();return}
 if(q==='glide approve'){if(pending?.voiceOK)approve();return}
 if(config.wake&&!/^hey glide[ ,]/.test(q))return
 submit(data.replace(/^hey glide[, ]+/i,''));break
 }
 }
}
$('composer').onsubmit=e=>{e.preventDefault();const t=$('text').value;if(t.trim())submit(t);else if(busy)stop()}
$('text').oninput=draw
$('allow').onclick=approve;$('cancel').onclick=()=>stop()
$('quit').onclick=()=>call('quit')
$('mic').onclick=$('miniMic').onclick=()=>setMic(!listening)
$('miniStop').onclick=()=>stop()
$('brand').onpointerdown=$('miniText').onpointerdown=e=>{if(!e.button)call('drag')}
$('expand').onclick=$('collapse').onclick=()=>{compact=!compact;view('main')}
$('audio').onclick=()=>{config.speak=!config.speak;$('speak').checked=config.speak;if(!config.speak){quietUntil=0;call('say','');if(!busy)call('stop')}draw()}
for(const m of ['guide','assist'])$(m).onclick=()=>{stop(true);mode=m;show(m==='guide'?'Guidance only':'Assist',m==='guide'?'What can I point out?':'What should we do?',m==='guide'?'No clicks or keystrokes will be sent.':'You approve each input before it runs.')}
for(const b of $('examples').children)b.onclick=()=>submit(b.textContent)
function settings(){
 let p=$('provider').value
 $('modelFields').hidden=p==='basic';$('keyLabel').hidden=$('voiceLabel').hidden=p!=='cloud'
 $('model').value=p===config.provider?config.model:p==='local'?'qwen2.5vl:7b':'gpt-5-mini'
 $('disclosure').textContent=p==='basic'?'Uses Windows speech and visible control labels. No screenshots or internet required.':(p==='local'?'Ollama on this PC':'OpenAI (API charges may apply)')+' receives the current window image, labels, request and recent turns for vision tasks and follow-up steps. Hide private content first.'
}
$('provider').onchange=settings
$('prefs').onclick=()=>{
 if(!$('settings').hidden)return view('main')
 stop(true);if(listening)setMic(false)
 for(const k of ['provider','key'])$(k).value=config[k]
 for(const k of ['speak','wake','neural','challenge'])$(k).checked=config[k]
 settings();view('settings')
}
$('save').onclick=()=>{
 if(config.provider!==$("provider").value){history=[];$("heard").textContent=""}
 for(const k of ['provider','key','model'])config[k]=$(k).value.trim()
 if(config.provider!=='cloud')config.key=''
 $('key').value=''
 for(const k of ['speak','wake','neural','challenge'])config[k]=$(k).checked
 view('main');show('Ready','What should we do?',config.provider==='basic'?'Using Windows controls.':'Vision is on · '+config.model)
}
$('historyBtn').onclick=()=>{
 if(!$('archive').hidden)return view('main')
 if(busy)stop()
 const log=$('log');log.replaceChildren()
 if(!history.length)log.textContent='No requests yet.'
 for(const h of history.slice().reverse()){
 let row=document.createElement('article');row.textContent=h.request+'\n'+(h.reply||'Interrupted');log.append(row)
 }
 view('archive')
}
$('clear').onclick=()=>{history=[];$('log').textContent='Session cleared.';$('heard').textContent='';show('Ready','What should we do?')}
$('back').onclick=()=>view('main')
document.addEventListener('keydown',e=>{if(e.key==='Escape'){stop();compact=false;view('main')}})
call('init').then(title=>{current=title;draw()})
draw()
})()
