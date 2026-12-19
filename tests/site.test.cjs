// Dependency-free deterministic test through the shipping JavaScript's public button events.
// Run from any directory: node --test tests/site.test.cjs
const assert = require('node:assert/strict');
const test = require('node:test');
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const vm = require('node:vm');
const root = join(__dirname, '..');
const js = readFileSync(join(root,'site.js'),'utf8');
const html = readFileSync(join(root,'index.html'),'utf8');
class Element extends EventTarget {
  constructor() { super(); this.dataset={}; this.attrs={}; this.disabled=false; this.hidden=false; }
  setAttribute(key,val) { this.attrs[key]=val; }
  focus() { this.focused=true; }
  click() { if(!this.disabled)this.dispatchEvent(new Event('click')); }
}
function page(reduce=false) {
  const el=Object.fromEntries([...html.matchAll(/\bid="([^"]+)"/g)].map(([,id])=>[id,new Element()]));
  const buttons=[...html.matchAll(/data-mode="([^"]+)"/g)].map(([,mode])=>Object.assign(new Element(),{dataset:{mode}}));
  const links=[...html.matchAll(/data-example="([^"]+)"/g)].map(([,example])=>Object.assign(new Element(),{dataset:{example}}));
  const frame=new Element(); frame.querySelectorAll=()=>buttons;
  const glyph=new Element(); el.play.querySelector=()=>glyph;
  const document=Object.assign(new EventTarget(), {hidden:false,querySelector:()=>frame,getElementById:id=>el[id],querySelectorAll:()=>links});
  const motion=Object.assign(new EventTarget(),{matches:reduce});
  const window=Object.assign(new EventTarget(),{matchMedia:()=>motion});
  const timers=[];
  vm.runInNewContext(js,{document,window,setTimeout(fn){timers.push(fn);return timers.length;},clearTimeout(){}});
  return {el,buttons,links,frame,timers,motion,document,window};
}
test('ready, play, pause, resume, reset, replay are deterministic even if a cancelled callback runs',()=>{
 const {el,frame,timers}=page();
 assert.equal(frame.dataset.progress,'0');
 el.play.click(); const old=timers[0]; assert.equal(frame.dataset.progress,'1');
 el.play.click();assert.equal(frame.dataset.paused,'true'); old(); assert.equal(frame.dataset.progress,'1');
 el.play.click();const live=timers[1];old();assert.equal(frame.dataset.progress,'1');live();assert.equal(frame.dataset.progress,'2');
 el.play.click();el.reset.click();timers[2]();assert.equal(frame.dataset.progress,'0');
});
test('switching via feature anchors clears old timers and marks only the selected button',()=>{
 const {el,frame,links,buttons,timers}=page(); el.play.click();
 links[1].click();timers[0]();assert.equal(frame.dataset.scene,'find');assert.equal(frame.dataset.progress,'0');
 assert.deepEqual(buttons.map(b=>b.attrs['aria-pressed']),['false','true','false']);
 el.play.click();timers[1]();assert.equal(frame.dataset.progress,'2');assert.match(el.feedback.textContent,/pointer has not moved/);
});
test('review never advances on its own, can decline, approve once, and reset without approval',()=>{
 const {el,frame,buttons,timers}=page();buttons[2].click();el.play.click();
 assert.equal(frame.dataset.progress,'1');assert.equal(el['review-controls'].hidden,false);assert.equal(timers.length,0);
 el.cancel.click();assert.equal(frame.dataset.progress,'3');el.allow.click();assert.equal(frame.dataset.progress,'3');
 el.play.click();el.allow.click();assert.equal(frame.dataset.progress,'2');assert.equal(el['review-controls'].hidden,true);
 el.play.click();el.reset.click();el.allow.click();assert.equal(frame.dataset.progress,'0');
});
test('reduced motion completes immediately but still requires review choice',()=>{
 const {el,buttons,frame,timers}=page(true);el.play.click();assert.equal(frame.dataset.progress,'2');assert.equal(timers.length,0);
 buttons[2].click();el.play.click();assert.equal(frame.dataset.progress,'1');
});
test('turning on reduced motion, hiding the page, and leaving invalidate pending transitions',()=>{
 const {el,frame,timers,window,document,motion}=page();el.play.click();
 const change=Object.assign(new Event('change'),{matches:true});motion.dispatchEvent(change);assert.equal(frame.dataset.progress,'2');
 el.play.click();document.hidden=true;document.dispatchEvent(new Event('visibilitychange'));timers.at(-1)();assert.equal(frame.dataset.paused,'true');
 window.dispatchEvent(new Event('pagehide'));timers.at(-1)();assert.equal(frame.dataset.progress,'0');
});
test('download controls are ordinary anchors to the exact release binary',()=>{
 const a=[...html.matchAll(/<a\b[^>]*href="([^"]+)"[^>]*>/g)].map(m=>m[1]);
 const direct='https://github.com/sivasaiboggu/SkyGlide/releases/download/v0.12.0-windows-rc.5/SkyGlide-Setup-x64-unsigned.exe';
 assert.equal(a.filter(x=>x===direct).length,3);assert.ok(a.includes(direct+'.sha256'));
});
