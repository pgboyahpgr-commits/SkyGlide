const test=require('node:test')
const assert=require('node:assert/strict')
const {priceGuide,spokenRequest,direct}=require('../ui/engine')
test('a natural browser launch still resolves to the fixed default-browser operation',()=>{
 for(const text of ['open the browser','hey can you just open the browser?','could you open my web browser please']){
  const d=direct(spokenRequest(text));assert.deepEqual(d,{kind:'open',value:'browser'},text)
 }
})
test('typed and spoken low-price guides never broaden to a purchase or a navigation',()=>{
 for(const text of ['Mark down the lowest price','Hey can you just mark the lowest price?',
  'Could you highlight the lowest visible price on this page?', 'show me the cheapest price','Please point to the lowest price here']){
  assert.equal(priceGuide(text),true,text);assert.equal(priceGuide(spokenRequest(text)),true,text)
 }
 for(const text of ['Buy the cheapest one','mark the lowest price and check out','Type mark the lowest price',
 'mark down all prices by 20%','mark the lowest price in another tab','find the lowest price online']){
  assert.equal(priceGuide(text),false,text)
 }
})
