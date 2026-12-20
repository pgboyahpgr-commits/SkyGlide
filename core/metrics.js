// Fixed metric names and bounded, volatile durations only. Never record
// bridge arguments, model responses, device IDs, screen text or user input.
const VoiceMetrics=(()=>{
 const samples=new Map()
 const now=()=>performance.now()
 let speech=0,end=0,final=0,first=false
 function add(key,start){
  if(!start)return
  const values=samples.get(key)||[]
  if(values.length===128)values.shift()
  values.push(Math.round((now()-start)*10)/10)
  samples.set(key,values)
 }
 function signal(name){
  if(name==='soundStart'){speech=now();first=true;end=final=0}
  if(name==='soundEnd')end=now()
  if(name==='partial'&&first){add('firstPartial',speech);first=false}
  if(name==='heard'){add('speechToFinal',speech);add('endToFinal',end);final=now();speech=end=0}
  if(['locked','stop','micError','uncertain','unclear'].includes(name)){
   speech=end=final=0
   if(name==='locked')samples.clear()
  }
 }
 function dispatch(){
  add('finalToDispatch',final)
  final=0
 }
 function snapshot(){return Object.fromEntries([...samples].map(([key,v])=>[key,v.slice()]))}
 return {signal,dispatch,add,now,snapshot}
})()
