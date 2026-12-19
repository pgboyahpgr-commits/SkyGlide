// A microphone grant for text-only conversation. It is never shared with the
// desktop command parser. Closing the session also closes the microphone.
let talk=null
function endTalk(){
 const session=talk
 if(!session)return
 talk=null
 clearTimeout(session.timeout)
 session.turns.length=0
 session.output=''
 stop(true)
 setMic(false)
 $('heard').textContent=''
 show('Conversation ended','Microphone off.','Local conversation cleared.')
}
// The untimed grant requires its own button. A voice offer cannot select it.
$('talkStart').onclick=()=>startTalk(false)
$('talkContinuous').onclick=()=>startTalk(true)
function startTalk(continuous){
 if(!['local','studio'].includes(config.provider)||!config.model||saved.speechInput==='whisper'){
  $('sessionNote').textContent='Select Ollama or LM Studio and built-in or Windows speech first.'
  $('talkError').textContent=$('sessionNote').textContent
  return
 }
 $('talkError').textContent=''
 stop(true);watchOff()
 hands=false;compact=true;view('main')
 talk={provider:config.provider,model:config.model,turns:[],output:'',until:0,
       timeout:continuous?null:setTimeout(endTalk,300000),expires:continuous?Infinity:performance.now()+300000}
 if(listening)show('Listening','Ask a question','Local conversation · no desktop actions')
 else setMic(true)
}
function speakProgress(text,final=false){
 const session=talk
 if(!session||!text.startsWith(session.output))return
 const rest=text.slice(session.output.length)
 const phrase=final?rest:rest.match(/^[\s\S]*?[.!?।。](?:\s|$)/u)?.[0]
 if(!phrase)return
 if(!session.output)record('Question to first speech request',session.started)
 session.output+=phrase
 session.until=performance.now()+Math.max(1800,session.output.length*110)
 const turn=gen
 call('phrase',phrase,String(turn)).catch(()=>{
  if(session===talk&&turn===gen){
   endTalk();compact=false;view('main')
   show('Conversation ended','Windows speech is unavailable.','Microphone off. Check your installed voices.')
  }
 })
}
async function talkTurn(text){
 const session=talk
 if(!session||!text||text.length>800)return
 stop(true)
 const turn=gen
 session.output='';session.until=0
 session.started=performance.now()
 busy=true
 show('Talking',text,'Local text only')
 const local=session.provider==='local'
 const turns=session.turns.filter(t=>Date.now()-t.time<300000)
 const messages=Engine.conversation((turns.length?'Follow up ':'Ask ')+text,turns,Date.now())
 messages[0].content+=' Use two short spoken sentences. No markdown.'
 stream={g:turn,started:performance.now(),read:Engine.replyStream(local)}
 try{
  const raw=await call('chat',session.provider,'',JSON.stringify({model:session.model,messages,stream:true}),String(turn))
  if(turn!==gen||session!==talk)return
  const answer=Engine.replyStream(local)(raw,true)
  speakProgress(answer,true)
  session.turns=[...turns,{question:text,answer,time:Date.now()}].slice(-3)
  busy=false;show('Listening',answer,'Ask a follow-up or say “Stop listening”.')
 }catch{
  if(turn===gen&&session===talk){
   endTalk();compact=false;view('main')
   show('Conversation ended','Check the local model and start again.','Microphone off.')
  }
 }finally{if(stream?.g===turn)stream=null}
}
function talkEvent(name,data){
 if(!talk)return false
 if(performance.now()>=talk.expires){endTalk();return !['locked','configured','target'].includes(name)}
 if(['toggleMic','dockMic','focus','micError','stop','endSession','locked','preferences','configured'].includes(name)){
  endTalk()
  return ['toggleMic','dockMic','stop','endSession'].includes(name)
 }
 if(name==='quiet'){talk.until=performance.now()+450;return true}
 if(name==='micReady'){show('Listening','Ask a question','Local conversation · no desktop actions');return true}
 if(name==='draft'){if(!busy)show('Listening',String(data).trim());return true}
 if(['unclear','uncertain'].includes(name))return true
 if(name!=='partial'&&name!=='heard')return false
 const part=Engine.speech(data,wakePhrase,config.wake)
 const text=part.body.trim()
 if(/^(stop listening|end conversation|exit conversation)$/i.test(Engine.norm(text))||/^stop listening$/i.test(Engine.norm(data))){
  endTalk();return true
 }
 if(name==='heard'&&Engine.norm(data)==='stop'&&!busy){endTalk();return true}
 if(!part.interrupt&&!text)return true
 // Suppress exact snippets of the synthesized voice. This is not acoustic
 // echo cancellation. In a noisy room use headphones or enable the wake phrase.
 const echo=x=>x.normalize().toLowerCase().replace(/[^\p{L}\p{M}\p{N}]+/gu,' ').trim()
 if(!part.interrupt&&performance.now()<talk.until&&echo(talk.output).includes(echo(text)))return true
 if(part.interrupt||busy||performance.now()<talk.until){
  stop(true);talk.output='';talk.until=0
  if(speechStart)record('Speech onset to interrupt request',speechStart)
  show('Interrupted','Listening…')
 }
 if(name==='heard'&&text&&(!part.interrupt||part.redirect))talkTurn(text)
 else if(name==='partial'&&text)show('Listening',text)
 return true
}
