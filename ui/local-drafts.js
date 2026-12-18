// Tiny, offline nearest-exemplar intent model. Its only outputs are IDs, never
// executable strings; a second semantic check anchors each ID to the utterance.
const LocalDrafts=(()=>{
 'use strict'
 const rows=[
 ['notepad','Open Notepad',/\b(notepad|scratchpad|text editor)\b/,'open notepad|launch my text editor|bring up the scratchpad|open a blank text editor'],
 ['calculator','Open Calculator',/\b(calculator|calc|adding machine)\b/,'open calculator|bring up the calculator|launch calc|open the adding machine'],
 ['pictures','Open Pictures',/\b(pictures|photos)\b/,'open pictures|show my pictures folder|bring up my photos folder'],
 ['downloads','Open Downloads',/\bdownloads\b/,'open downloads|show my downloads folder|bring up the downloads folder'],
 ['documents','Open Documents',/\bdocuments\b/,'open documents|show my documents folder|bring up the documents folder'],
 ['left','Snap left',/\bleft\b/,'snap left|move it to the left half|put this window on the left side|dock it left'],
 ['right','Snap right',/\bright\b/,'snap right|move it to the right half|put this window on the right side|dock it right'],
 ['center','Center',/\b(center|centre|middle)\b/,'center the window|place it in the middle|move it to the centre of the screen'],
 ['maximize','Maximize',/\b(maximi[sz]e|fill|whole screen)\b/,'maximize it|maximise this window|fill the screen|make this window fill the display|use the whole screen'],
 ['restore','Restore',/\b(restore|previous size|normal size|old size)\b/,'restore the window|put it back to its previous size|return it to normal size|use its old size'],
 ['scrollup','Scroll up',/\b(scroll|page|move)\b.*\b(up|earlier)\b/,'scroll up|move up the page|go a page up|scroll earlier'],
 ['scrolldown','Scroll down',/\b(scroll|page|move)\b.*\b(down|further)\b/,'scroll down|move down the page|go a page down|scroll further'],
 ['zoomin','Zoom in',/\bzoom in\b|\b(text|print|letters)\b.*\b(bigger|larger)\b/,'zoom in|make the text bigger|make the letters larger|make print bigger'],
 ['zoomout','Zoom out',/\bzoom out\b|\b(text|print|letters)\b.*\b(smaller|tinier)\b/,'zoom out|make the text smaller|make the letters tinier|make print smaller'],
 ['resetzoom','Reset zoom',/\b(reset|normal|original)\b.*\bzoom\b|\bzoom\b.*\b(normal|original)\b/,'reset zoom|use normal zoom|return zoom to normal|use original zoom']
 ]
 const stop=new Set('a an the please my your this that it to for me of on in one its i can you could would just i would like to now'.split(' '))
 const tokens=s=>new Set(s.toLowerCase().split(/[^a-z]+/).filter(w=>w&&!stop.has(w)))
 const examples=rows.flatMap(([id,,,phrases])=>phrases.split('|').map(s=>[id,tokens(s)]))
 const vocab=new Set(examples.flatMap(([,v])=>[...v]))
 const weight=new Map([...vocab].map(w=>[w,1+Math.log((1+examples.length)/(1+examples.filter(([,v])=>v.has(w)).length))]))
 const norm=v=>Math.sqrt([...v].reduce((a,k)=>a+(weight.get(k)||0)**2,0))
 const similarity=(a,b)=>[...a].reduce((s,k)=>s+(b.has(k)?(weight.get(k)||0)**2:0),0)/(norm(a)*norm(b)||1)
 const bad=/\b(no|not|never|dont|don't|instead|unless|without|except|avoid|ignore|if|send|post|share|type|enter|paste|click|install|delete|remove|rename|overwrite|save|download|uninstall|upload|close|hide|kill|shut|shutdown|disable|enable|edit|create|search|find|change|modify|move files|pay|buy|password|token|secret|terminal|shell|script|code|command|run|execute|email|file|account)\b/i
 const raw=s=>s.trim().toLowerCase().replace(/[.,!?]+$/,'')
 function request(s){
  if(typeof s!=='string'||!/^draft (?:a |my )?plan\b/i.test(s.trim()))return null
  let input=s.trim().replace(/^draft (?:a |my )?plan\b\s*[:,-]?\s*(?:(?:to|for)\s+)?/i,'')
  if(!input||input.length>280||!/^[A-Za-z ,.'?!-]+$/.test(input)||bad.test(input))throw Error('Use a short, affirmative navigation request. No request sent and no actions taken.')
  const parts=input.split(/\s*,?\s*\b(?:and then|then|after that|and)\b\s*/i).map(raw)
  if(!parts.length||parts.length>4||parts.some(x=>!x||x.length>100))throw Error('Ask for one to four short navigation steps.')
  return {input,parts}
 }
 function matches(id,part){const entry=rows.find(r=>r[0]===id);return !!entry&&entry[2].test(part)&&rows.filter(r=>r[2].test(part)).length===1}
 function eligible(q){return q.parts.every(part=>rows.filter(row=>row[2].test(part)).length===1)}
 function classify(q){
  const ids=[]
  for(const part of q.parts){
   const v=tokens(part)
   if(!v.size||[...v].some(w=>!vocab.has(w)))return null
   const ranked=rows.map(([id])=>[id,Math.max(...examples.filter(e=>e[0]===id).map(e=>similarity(e[1],v))) ]).sort((a,b)=>b[1]-a[1])
   if(ranked[0][1]<.52||ranked[0][1]-ranked[1][1]<.08||!matches(ranked[0][0],part))return null
   ids.push(ranked[0][0])
  }
  return ids
 }
 function modelReply(wire,q){
  if(typeof wire!=='string'||wire.length>16384)throw Error('Invalid local reply.')
  const response=JSON.parse(wire),body=response?.message?.content
  if(response.done!==true||(response.done_reason&&response.done_reason!=='stop')||response.message?.tool_calls||
    (response.message?.role&&response.message.role!=='assistant')||typeof body!=='string'||body.length>512)throw Error('Incomplete local reply.')
  const p=JSON.parse(body)
  if(!p||Array.isArray(p)||Object.keys(p).length!==1||!Object.hasOwn(p,'steps')||!Array.isArray(p.steps)||
    p.steps.length!==q.parts.length||p.steps.some((id,i)=>typeof id!=='string'||!matches(id,q.parts[i])))throw Error('No supported draft. Nothing ran.')
  return p.steps
 }
 function labels(ids,engine){
  if(!Array.isArray(ids)||ids.length<1||ids.length>4)throw Error('Invalid local draft.')
  return ids.map(id=>{const row=rows.find(r=>r[0]===id);if(!row||engine.reviewedStep(row[1])!==row[1])throw Error('Unknown navigation step.');return row[1]})
 }
 return Object.freeze({request,eligible,classify,modelReply,labels})
})()
if(typeof module!=='undefined')module.exports=LocalDrafts
