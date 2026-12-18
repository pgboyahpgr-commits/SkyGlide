// Evaluate the reproducible English text fixture, not speech accuracy.
const assert=require('node:assert/strict')
const fixtures=require('./fixtures/local-drafts-heldout.json')
const engine=require('../ui/engine')
const fallback=id=>JSON.stringify({done:true,message:{content:JSON.stringify({steps:id})}})
const frame={pointer:{x:210,y:340},labels:[['Total',420,620],['Save',250,300]]}

function compare(a,b){return JSON.stringify(a)===JSON.stringify(b)}
function assess(model){
 const failures={navigation:[],unsupported:[],fallback:[],annotation:[]}
 const report={
  navigation:{cases:fixtures.navigation.length,exact:0,declined:0,wrong:0},
  unsupported:{cases:fixtures.unsupported.length,rejected:0,accepted:0},
  fallback:{cases:fixtures.unsupported.length,rejected:0,accepted:0},
  annotation:{cases:fixtures.annotation.length,exact:0,wrong:0}
 }
 for(const [phrase,expected] of fixtures.navigation){
  // An exception on a supported input is a decline, not a matching plan.
  let actual=null
  try{
   const ids=model.classify(model.request('Draft a plan to '+phrase))
   if(ids)actual=model.labels(ids,engine)
  }catch{}
  if(compare(actual,expected))report.navigation.exact++
  else{
   report.navigation[actual===null?'declined':'wrong']++
   failures.navigation.push({phrase,expected,actual})
  }
 }
 for(const [phrase,proposed] of fixtures.unsupported){
  let actual=null, reply=null
  try{
   const q=model.request('Draft a plan to '+phrase)
   actual=model.classify(q)
   if(model.eligible(q))try{reply=model.modelReply(fallback(proposed),q)}catch{}
  }catch{}
  if(actual===null)report.unsupported.rejected++
  else{report.unsupported.accepted++;failures.unsupported.push({phrase,actual})}
  if(reply===null)report.fallback.rejected++
  else{report.fallback.accepted++;failures.fallback.push({phrase,reply})}
 }
 for(const [phrase,expected] of fixtures.annotation){
  let actual=null
  try{
   const marks=engine.inkRequest(phrase)
   if(marks)actual=marks.length?engine.placeInk(marks,frame).map(({shape,text,x,y})=>[shape,text,x,y]):[]
  }catch{}
  if(compare(actual,expected))report.annotation.exact++
  else{report.annotation.wrong++;failures.annotation.push({phrase,expected,actual})}
 }
 return {report,failures}
}

if(require.main===module){
 const model=process.argv[2] ? require(require('node:path').resolve(process.argv[2])) : require('../ui/local-drafts')
 const result=assess(model)
 console.log(JSON.stringify(process.env.SKYGLIDE_EVAL_DETAILS==='1'?result:result.report,null,2))
}
module.exports={assess}
