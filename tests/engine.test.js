const test=require('node:test'),assert=require('node:assert/strict'),E=require('../ui/engine.js')
test('only allowlisted apps and keys',()=>{
 for(const value of ['cmd.exe','file:///boot','powershell','chrome.exe /C'])assert.throws(()=>E.check({kind:'open',value}))
 assert.throws(()=>E.check({kind:'key',value:'win+r'}))
 assert.equal(E.direct('open Calculator.').value,'calculator')
 assert.equal(E.direct('open file explorer').value,'explorer')
})
test('guide never sends input',()=>{
 for(const kind of ['click','double','scroll','type','open','key'])assert.ok(['point','answer'].includes(E.review({kind},'guide').kind))
})
test('coordinates validated',()=>{
 for(const x of [NaN,1.5,-1,1000,'4',null,undefined])assert.throws(()=>E.check({kind:'click',x,y:55}))
})
test('dictation keeps case and rejects control characters',()=>{
 assert.equal(E.check(E.direct('type Hello, సాయి!')).value,'Hello, సాయి!')
 assert.throws(()=>E.check({kind:'type',value:'test\nenter'}))
})
test('label disambiguation',()=>{
 let a=E.direct('Click save')
 assert.throws(()=>E.locate(a,[['Save',0,1],['Save',1,3]]))
 assert.equal(E.locate(a,[['Save',0,1],['Save as',1,3]]).x,0)
})
test('provider schemas separate the image from instructions',()=>{
 const frame={image:'xyz',labels:[],title:'Sample'}
 for(const p of ['local','cloud']){
 const plan=E.plan('ask',frame,[],[],'assist',p,'model')
 assert.equal(plan.stream,false)
 assert.ok(!plan.messages[0].content.includes('xyz'))
 assert.ok(JSON.stringify(plan.messages[1]).includes('xyz'))
 }
})
