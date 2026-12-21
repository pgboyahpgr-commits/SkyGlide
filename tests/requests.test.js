const {test}=require('node:test')
const assert=require('node:assert/strict')
const R=require('../ui/requests.js')
const Engine=require('../ui/engine.js')
const Tasks=require('../ui/tasks.js')
test('spoken and typed calculator expressions stay numeric',()=>{
 for(const q of ['in calculator add 7+6','In Calculator add seven plus six.', 'open calculator then add 7 and 6','add 7 to 6 in calculator']){
  const {value}=R.parse(q)
  assert.equal(value,'7+6')
  assert.match(Engine.direct(value).note,/= 13$/)
 }
 assert.equal(R.parse('in calculator subtract 4 from 9').value,'9-4')
 for(const q of ['in calculator add 7+6 then pay','in calculator multiply 5+6','in calculator add 7;alert(1)'])assert.equal(R.parse(q),null)
})
test('fixed sites, never URLs supplied by a transcript',()=>{
 for(const name of ['You Tube','Google','Maps','Git Hub','Reddit','Wikipedia','Bing','Duck Duck Go','Spotify','Amazon','Stack Overflow','Hacker News','MDN','arXiv','X']){
  for(const q of ['Open '+name+' and search for A & B','search '+name+' for A & B','find A & B on '+name]){
   assert.deepEqual(R.parse(q),{kind:'site',provider:name.toLowerCase().replaceAll(' ',''),value:'A & B'})
  }
 }
 assert.equal(R.parse('search https://bad.example for demo'),null)
 assert.equal(R.parse('search xbox for demo'),null)
 assert.equal(R.parse('search github for hello\nworld'),null)
})
test('requests bind the app, preserve literal tails and reject unsafe plans',()=>{
 assert.deepEqual(R.context('In Spotify tap Search'),{app:'Spotify',action:'click Search'})
 assert.deepEqual(R.context('on this website scroll down'),{app:'',action:'scroll down'})
 assert.equal(R.context('Open a new tab'),null)
 assert.equal(R.parse('In Notepad write orange, then apple').value,'orange, then apple')
 assert.deepEqual(Engine.appMatches('Xelegram',['Telegram Desktop']),['Telegram Desktop'])
 const steps=['open Telegram Desktop','scroll down','click search']
 assert.equal(Tasks.compile(steps,steps.join(' then '),null,'Telegram Desktop')[0].kind,'installed')
 assert.throws(()=>Tasks.compile(['open Telegram Desktop','click pay'],'open Telegram Desktop then click pay',null,'Telegram Desktop'))
})
