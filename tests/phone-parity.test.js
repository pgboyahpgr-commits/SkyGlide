const {test}=require('node:test')
const assert=require('node:assert/strict')
const {direct,spokenRequest}=require('../ui/engine')
test('local answers need no screen, key or model',()=>{
 for(const [question,answer] of [
  ['18 times 4','18 × 4 = 72'],['eighteen times four','18 × 4 = 72'],
  ['What is 0.1 plus 0.2?', '0.1 + 0.2 = 0.3'],['0 - 0','0 - 0 = 0'],
  ['-5 * 2','-5 × 2 = -10'],['10/2','10 ÷ 2 = 5'],
  ['10 divided by zero','You can’t divide by zero.'],
  ['5 miles to km','5 miles = 8.047 km'],['1 km in miles','1 km = 0.621 miles']
 ]){
  assert.deepEqual(direct(question),{kind:'answer',note:answer})
  assert.deepEqual(direct(spokenRequest(question)),{kind:'answer',note:answer})
 }
})
test('reject extra operands, unsupported syntax and chained actions',()=>{
 for(const text of ['1+2 then open Chrome','1+2;3','1+2+3','1e4 * 3','3 * ()','1/0 and pay','1.0000001 * 5']){
  assert.equal(direct(text),undefined)
 }
 assert.deepEqual(direct('type 1+2'),{kind:'type',value:'1+2'})
 assert.deepEqual(direct('search for 1+2'),{kind:'search',value:'1+2'})
})
