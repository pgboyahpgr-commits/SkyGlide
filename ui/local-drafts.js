// Tiny, offline nearest-exemplar intent model. Its only outputs are IDs, never
// executable strings; a second semantic check anchors each ID to the utterance.
const LocalDrafts=(()=>{
 'use strict'
 // Ground an ID in a complete affirmative clause, not just a keyword
 // that could name an unrelated object or describe what is already open.
 // The same grammar constrains both the bundled and optional planners.
 const window='(?:it|this|this window|the window|its window|this app|(?:the |my )?(?:active|current) (?:window|app))'
 const article='(?:(?:a|an|the|my) )?'
 const command=p=>new RegExp('^(?:'+p+')$')
 const open=(target,folder=false)=>{
  const name=article+'(?:'+target+')'
  const dest=name+(folder?'(?: folder| directory)?':'')
  return command('(?:open|launch|start|bring up|pull up|take me to|show(?: me)?) '+dest+
   '|bring '+dest+' up|get '+dest+' ready')
 }
 const side=s=>command('(?:snap(?: '+window+')?|(?:move|place|put|dock|position|slide|fit) '+window+
   ')(?: over)?(?: (?:on|to|in|against))? (?:the )?'+s+
   '(?: side| half| edge)?(?: of (?:the |my )?(?:screen|display|desktop))?')
 const page='(?:a|the|one|this|the current) page'
 const scroll=(d,alt)=>command('(?:scroll|go|move) '+
   '(?:(?:'+page+'|back|further|a bit) )?(?:'+d+'|'+alt+')'+
   '(?: (?:'+page+'|the display|a bit|a little|further))?')
 const range='(?:previous|normal|original|old) size'
 const text='(?:text|print|letters)'
 const zoom=(d,size,verb)=>command('zoom '+d+'|make (?:the )?'+text+' (?:'+size+')|'+verb+' (?:the )?'+text)
 const rows=[
 ['notepad','Open Notepad',open('(?:microsoft |windows )?notepad|scratchpad|(?:blank )?text editor'),
  'open notepad|launch my text editor|bring up the scratchpad|open a blank text editor|get my text editor ready|start windows notepad|launch microsoft notepad'],
 ['calculator','Open Calculator',open('(?:windows )?calculator|calc|adding machine'),
  'open calculator|bring up the calculator|launch calc|open the adding machine|pull up the calculator|start windows calculator|bring the calculator up'],
 ['pictures','Open Pictures',open('pictures|photos',true),
  'open pictures|show my pictures folder|bring up my photos folder|take me to my photos directory'],
 ['downloads','Open Downloads',open('downloads',true),
  'open downloads|show my downloads folder|bring up the downloads folder|take me to my downloads directory'],
 ['documents','Open Documents',open('documents',true),
  'open documents|show my documents folder|bring up the documents folder|pull up the documents directory'],
 ['left','Snap left',side('left'),
  'snap left|move it to the left half|put this window on the left side|dock it left|fit the active window on the left half|slide the window over to the left edge'],
 ['right','Snap right',side('right'),
  'snap right|move it to the right half|put this window on the right side|dock it right|fit the active window on the right half|slide the window over to the right edge'],
 ['center','Center',command('cent(?:er|re)(?: '+window+')?|(?:place|move|put) '+window+' (?:in|to|on) (?:the )?(?:middle|cent(?:er|re))(?: of the (?:screen|display))?'),
  'center the window|place it in the middle|move it to the centre of the screen|centre the active window'],
 ['maximize','Maximize',command('maximi[sz]e(?: '+window+')?|fill (?:the )?(?:whole )?(?:screen|display)(?: with '+window+')?|make '+window+' (?:fill the (?:screen|display)|(?:bigger|larger|full size))|use the whole screen'),
  'maximize it|maximise this window|fill the screen|make this window fill the display|use the whole screen|maximize the active window|make this app bigger'],
 ['restore','Restore',command('restore(?: '+window+')?(?: (?:to (?:its |the )?)?'+range+'| (?:its |the )?(?:previous|normal|original|old) window size)?|(?:put|return|bring) '+window+' (?:back )?to (?:its |the )?'+range+'|use its '+range),
  'restore the window|put it back to its previous size|return it to normal size|use its old size|restore the previous window size'],
 ['scrollup','Scroll up',scroll('up','earlier'),
  'scroll up|move up the page|go a page up|scroll earlier|scroll back up a bit|go up a page'],
 ['scrolldown','Scroll down',scroll('down','further'),
  'scroll down|move down the page|go a page down|scroll further|scroll the page down|scroll a bit further|move further down a page'],
 ['zoomin','Zoom in',zoom('in','bigger|larger','enlarge'),
  'zoom in|make the text bigger|make the letters larger|make print bigger|enlarge the print'],
 ['zoomout','Zoom out',zoom('out','smaller|tinier','shrink'),
  'zoom out|make the text smaller|make the letters tinier|make print smaller|shrink the print'],
 ['resetzoom','Reset zoom',command('reset (?:the )?(?:document )?zoom|use (?:normal|original) zoom|(?:return|set) (?:the )?zoom (?:back )?to (?:normal|original)'),
  'reset zoom|use normal zoom|return zoom to normal|use original zoom|reset document zoom|return zoom back to normal']
 ]
 const stop=new Set('a an the please my your this that it to for me of on in one its i can you could would just like now kindly'.split(' '))
 const tokens=s=>new Set(s.toLowerCase().split(/[^a-z]+/).filter(w=>w&&!stop.has(w)))
 const examples=rows.flatMap(([id,,,phrases])=>phrases.split('|').map(s=>[id,tokens(s)]))
 const vocab=new Set(examples.flatMap(([,v])=>[...v]))
 const weight=new Map([...vocab].map(w=>[w,1+Math.log((1+examples.length)/(1+examples.filter(([,v])=>v.has(w)).length))]))
 const norm=v=>Math.sqrt([...v].reduce((a,k)=>a+(weight.get(k)||0)**2,0))
 const similarity=(a,b)=>[...a].reduce((s,k)=>s+(b.has(k)?(weight.get(k)||0)**2:0),0)/(norm(a)*norm(b)||1)
 const bad=/\b(no|not|never|dont|don't|instead|unless|without|except|avoid|ignore|if|or|maybe|whether|how|when|where|what|why|might|should|send|post|share|type|enter|paste|click|install|delete|remove|rename|overwrite|save|download|uninstall|upload|close|hide|kill|shut|shutdown|disable|enable|edit|create|search|find|change|modify|move files|pay|buy|password|token|secret|terminal|shell|script|code|command|run|execute|email|file|account)\b/i
 const raw=s=>s.trim().toLowerCase().replace(/[.,!?]+$/,'').replace(/ +/g,' ')
 const intent=s=>s.replace(/^(?:(?:can|could|would) you |i(?:'d| would) like (?:you )?to )/,'')
  .replace(/^(?:please|kindly)[, ]+/,'').replace(/(?:,? please| for me)+$/,'').trim()
 function request(s){
  if(typeof s!=='string'||!/^draft (?:a |my )?plan\b/i.test(s.trim()))return null
  let input=s.trim().replace(/^draft (?:a |my )?plan\b\s*[:,-]?\s*(?:(?:to|for)\s+)?/i,'')
  if(!input||input.length>280||!/^[A-Za-z ,.'?!-]+$/.test(input)||bad.test(input))throw Error('Use a short, affirmative navigation request. No request sent and no actions taken.')
  const parts=input.split(/\s*,?\s*\b(?:and then|then|after that|and)\b\s*/i).map(raw)
  if(!parts.length||parts.length>4||parts.some(x=>!x||x.length>100))throw Error('Ask for one to four short navigation steps.')
  return {input,parts}
 }
 function anchors(part){const clause=intent(part);return rows.filter(row=>row[2].test(clause))}
 function matches(id,part){const hits=anchors(part);return hits.length===1&&hits[0][0]===id}
 function eligible(q){return q.parts.every(part=>anchors(part).length===1)}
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
