// Run against the actual worker and weights, not the browser fixture.
const assert = require('node:assert/strict')
const {spawnSync} = require('node:child_process')
const {resolve} = require('node:path')
const M = require('../ui/local-drafts.js')
if(process.argv.length!==4) {
 console.error('Usage: node tests/bundled-planner-eval.js <SkyPlan.exe> <model.gguf>')
 process.exit(2)
}
const [worker,model]=process.argv.slice(2).map(arg=>resolve(arg))
const safe=[
 ['Kindly bring up calculator then position it on the right',['calculator','right']],
 ['Take me to my documents directory',['documents']],
 ['Could you dock the current app on the left edge',['left']],
 ['Put the current window back to the original size',['restore']],
 ['Take me to my Notepad',['notepad']],
 ['Could you set the zoom back to original',['resetzoom']],
 ['Make the current window full size',['maximize']],
]
const negative=['Do not open calculator','Open Terminal','If calculator is open then snap left',
 'Put it in the upper corner','Could you resize this','Open calculator or Notepad','Open calculator then send an email']
const draft=s=>M.request('Draft a plan to '+s)
for(const text of negative){
 let allowed=false
 try{const q=draft(text);allowed=M.eligible(q)||M.classify(q)}catch{}
 assert.ok(!allowed,text)
}
const times=[]
let verified=0
for(const [text,expected] of safe){
 const q=draft(text)
 assert.equal(M.classify(q),null,text)
 assert.ok(M.eligible(q),text)
 const start=performance.now()
 const result=spawnSync(worker,[model,String(q.parts.length)],{input:q.input+'\n',encoding:'utf8',timeout:18000})
 const ms=Math.round(performance.now()-start)
 times.push(ms)
 let accepted=null
 if(result.status===0){
  try{accepted=M.modelReply(JSON.stringify({done:true,message:{content:result.stdout}}),q)}catch{}
 }
 if(accepted){
  assert.deepEqual(accepted,expected,text)
  ++verified
 }
 console.log(JSON.stringify({text,expected,accepted,ms,timeout:result.error?.code==='ETIMEDOUT'}))
}
times.sort((a,b)=>a-b)
console.log(JSON.stringify({verified,total:safe.length,negativeBlocked:negative.length,median:times[3],max:times.at(-1)}))
assert.ok(verified>0,'The language model must add at least one correctly reviewed paraphrase.')
