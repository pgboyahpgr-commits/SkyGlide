const test=require('node:test')
const assert=require('node:assert/strict')
const R=require('../core/routing.js')
const E=require('../ui/engine.js')
const T=require('../ui/tasks.js')
test('times and units stay local and bounded',()=>{
 assert.equal(R.timer('Set a timer for five minutes.'),300)
 assert.equal(R.timer('24 hour timer'),86400)
 for(const s of ['25 hour timer','0 second timer','5 minutes','timer for 3 days'])assert.equal(R.timer(s),0)
 assert.equal(E.direct('convert 2 kg to g').note,'2 kg = 2000 g')
})
test('common speech artifacts and secret prompts never prepare actions',()=>{
 for(const s of ['[Music]','thank you for watching.','(Silence)','type password test','read my API key','\u202esend','go go go go go'])assert.ok(R.noise(s))
 assert.equal(R.normal("Where’s the Search button?"),'where is the Search button?')
 assert.equal(R.normal('type send this email'),'type send this email')
})
test('corrections are narrow and cannot insert unrelated work',()=>{
 assert.equal(R.steer('Wait, do it on the left.'),'snap left')
 assert.equal(R.steer('actually put it on the right'),'snap right')
 assert.equal(R.steer('left then buy now'),'')
})
test('sensitive targets do not qualify for automatic control clicks',()=>{
 for(const label of ['Pay','Send','Send money','Buy now','Install','Delete','Post','Confirm','Overwrite']){
  assert.ok(R.sensitive.test(label))
  assert.ok(!R.neutral.test(label))
 }
 assert.ok(R.privateView.test('Inbox - Outlook'))
 assert.ok(R.neutral.test('Search'))
 assert.equal(R.normal('send this email'),'click Send')
})
test('explicit chains can be long, invented loops and typed text are refused',()=>{
 const many=Array(64).fill('scroll down')
 assert.equal(T.compile(many,many.join(' then ')).length,64)
 assert.throws(()=>T.compile([...many,'scroll up'],many.join(' then ')))
 assert.throws(()=>T.compile(many,'scroll down'))
 assert.throws(()=>T.compile(['open notepad','type hello'],'open notepad'))
})
test('looping recognizer output must not become repeated actions',()=>{
 assert.ok(R.noise('Snap right, snap right, snap right, snap right.'))
 assert.ok(R.noise('Open Calculator. Open Calculator. Open Calculator.'))
 assert.ok(!R.noise('Open Calculator then snap left then open Notepad then snap right'))
 assert.ok(!R.noise('Scroll down then scroll down'))
})
