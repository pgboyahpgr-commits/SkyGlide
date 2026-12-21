const test=require('node:test')
const assert=require('node:assert/strict')
const Engine=require('../ui/engine.js')
const Tasks=require('../ui/tasks.js')
const local=text=>Tasks.compile(Tasks.parts(text),text)
test('named tools and browser commands survive ordinary variants',()=>{
 for(const word of ['claculator','caluclator','calculate or','calc'])assert.equal(Engine.direct('open '+word).value,'calculator')
 assert.equal(Engine.direct('close the active browser tab').value,'close tab')
 assert.equal(Engine.voiceRequest('But Neil them a long'),'')
})
test('chains keep literal text and validate every action',()=>{
 const text='Open Notepad then snap right and type Red, blue and green then yellow.'
 assert.deepEqual(local(text).map(a=>a.value),['notepad','snap right','Red, blue and green then yellow.'])
 assert.equal(Tasks.parts('type open edge then maximize'),null)
 assert.deepEqual(local('Open Calculator and Notepad').map(a=>a.value),['calculator','notepad'])
 assert.deepEqual(local('Open Chrome then new tab then zoom in').map(a=>a.value),['chrome','new tab','zoom in'])
 assert.deepEqual(local('Open Notepad then snap left then open Calculator then snap right').map(a=>a.value),['notepad','snap left','calculator','snap right'])
})
test('plans fail closed before dispatch',()=>{
 for(const steps of [['open calculator','open terminal'],['open paint','press enter'],['open edge','close tab'],['open notepad','type model text'],['open calculator','click 2'],['open edge','click Pay'],['open browser','search for credentials'],['maximize','open bad\napp'],['maximize',null],Array(9).fill('scroll down')])
  assert.throws(()=>Tasks.compile(steps,'Arrange my windows',[]))
 assert.throws(()=>Tasks.compile(['open edge','click Search'],'Open Edge then click Search',[]))
 assert.throws(()=>local('Open Notepad then type my password'))
 assert.throws(()=>Tasks.compile(['open notepad','maximize'],'Explain how to do that',[]))
})
test('speech formatting, close app names and curated web destinations',()=>{
 for(const [q,name] of Object.entries({
  'Open, You Tube.':'youtube','open Git Hub':'github','Open g mail':'gmail',
  'open the Chat G P T app':'chatgpt','open Google Crome':'chrome',
  'Open What’s App':'whatsapp','open file explore':'explorer',
  'Open Spotify please':'spotify','open calculatr':'calculator','open Spotfy':'spotify',
  'Open Microsoft Power Point':'powerpoint','Open v s code':'vs code'
 }))assert.equal(Engine.direct(q)?.value,name,q)
 assert.equal(Engine.direct('open termnal'),undefined)
 assert.equal(Engine.direct('open google.com/unknown'),undefined)
 assert.deepEqual(Engine.appMatches('TELEGRAN',['Telegram Desktop','Uninstall Telegram']),['Telegram Desktop'])
 assert.deepEqual(Engine.appMatches('Studio',['Studio Pro','Studio Lite','Studio Setup']),['Studio Pro','Studio Lite'])
 assert.deepEqual(Engine.appMatches('Quick',['Quick Start','Quick']),['Quick'])
 assert.deepEqual(Engine.appMatches('cmd',['cmd']),[])
})
test('only unique navigation targets allow typo correction',()=>{
 const resolve=(label,rows)=>Engine.locate({kind:'click',label,invoke:true},rows)
 assert.equal(resolve('serach',[['Search',5,12]]).value,'Search')
 assert.throws(()=>resolve('paay',[['Pay',5,12]]))
 assert.throws(()=>resolve('send',[['Send money',5,12]]))
 assert.throws(()=>resolve('serach',[['Search',5,12],['Search',8,7]]))
 assert.equal(resolve('second search',[['Search',5,12],['Search',8,7]]).x,5)
 assert.equal(Engine.locate(Engine.direct('circle search'),[['Search',5,12]]).shape,'circle')
})
