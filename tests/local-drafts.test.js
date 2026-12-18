const test=require('node:test'),assert=require('node:assert/strict')
const D=require('../ui/local-drafts'),E=require('../ui/engine')
const q=s=>D.request('Draft a plan to '+s)
const reply=steps=>JSON.stringify({done:true,message:{content:JSON.stringify({steps})}})
test('held-out everyday phrasing yields only local reviewed navigation labels',()=>{
 const pairs=[
 ['please open my calculator','Open Calculator'],['bring up my scratchpad','Open Notepad'],
 ['please show my downloads folder','Open Downloads'],['open my photos folder','Open Pictures'],
 ['bring up the documents folder','Open Documents'],['dock this window on the right','Snap right'],
 ['put the window on the left half','Snap left'],['place the window in the middle','Center'],
 ['fill the whole screen','Maximize'],['return this window to its old size','Restore'],
 ['move the page up','Scroll up'],['move the page down','Scroll down'],
 ['make the text larger','Zoom in'],['make the print smaller','Zoom out'],['return zoom to normal','Reset zoom']]
 for(const [s,y] of pairs)assert.deepEqual(D.labels(D.classify(q(s)),E),[y],s)
 assert.deepEqual(D.labels(D.classify(q('open my calculator then place it in the middle')),E),['Open Calculator','Center'])
 assert.equal(D.request('open calculator'),null)
})
test('unsupported, conflicting or conditional input does not become a command',()=>{
 for(const s of ['not open calculator','open terminal','open a file','delete my downloads','put this window on https://x.com','open calculator if I ask','type passwords','open notepad; start calculator','open downloads\nthen execute shell','a then b then c then d then e'])assert.throws(()=>q(s),s)
 for(const s of ['please arrange the galaxy','open both notepad calculator','put my cat on the left','bring up a web browser'])assert.equal(D.classify(q(s)),null,s)
})
test('structured model reply cannot select unrelated steps, arguments, tools or keys',()=>{
 const ask=q('kindly bring up calculator then position it on the right')
 assert.deepEqual(D.labels(D.modelReply(reply(['calculator','right']),ask),E),['Open Calculator','Snap right'])
 for(const ids of [[],['notepad','right'],['right','calculator'],['calculator','right','left'],['calculator',{key:'enter'}],['calculator','Open Chrome'],['__proto__','right']])assert.throws(()=>D.modelReply(reply(ids),ask))
 for(const bad of [{done:true,message:{role:'tool',content:'{}'}},{done:true,done_reason:'length',message:{content:'{}'}},{done:true,message:{tool_calls:[],content:'{}'}},{done:false,message:{content:'{"steps":["calculator","right"]}'}},{done:true,message:{content:'{"steps":["calculator","right"],"run":"yes"}'}},{done:true,message:{content:'plain text'}},{done:true,message:{content:'null'}}])assert.throws(()=>D.modelReply(JSON.stringify(bad),ask))
})
