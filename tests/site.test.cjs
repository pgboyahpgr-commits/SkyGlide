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
function page(reduce=false, withAnime=false) {
  const el=Object.fromEntries([...html.matchAll(/\bid="([^"]+)"/g)].map(([,id])=>[id,new Element()]));
  const buttons=[...html.matchAll(/data-mode="([^"]+)"/g)].map(([,mode])=>Object.assign(new Element(),{dataset:{mode}}));
  const links=[...html.matchAll(/data-example="([^"]+)"/g)].map(([,example])=>Object.assign(new Element(),{dataset:{example}}));
  const frame=new Element(), blips=Array.from({length:4},()=>new Element()), target=new Element();
 frame.querySelectorAll=selector=>selector === '.wave i' ? blips : buttons;
 frame.querySelector=selector=>selector === '.faux-main em' ? target : null;
  const glyph=new Element(); el.play.querySelector=()=>glyph;
  const document=Object.assign(new EventTarget(), {hidden:false,querySelector:()=>frame,getElementById:id=>el[id],querySelectorAll:()=>links});
  const motion=Object.assign(new EventTarget(),{matches:reduce});
  const window=Object.assign(new EventTarget(),{matchMedia:()=>motion});
  const timers=[], animations=[];
 if(withAnime)window.anime={stagger:ms=>ms,animate(target, options){
   const call={target,options,reverted:false,revert(){this.reverted=true;}};
   animations.push(call);return call;
 }};
  vm.runInNewContext(js,{document,window,setTimeout(fn){timers.push(fn);return timers.length;},clearTimeout(){}});
  return {el,buttons,links,frame,timers,motion,document,window,animations,blips,target};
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

test('trace follows the existing demo state, including pause, stale timers and cancellation',()=>{
 const {el,links,frame,timers}=page();
 const position=()=>['trace-request','trace-action','trace-outcome'].map(id=>el[id].attrs['aria-current']);
 assert.deepEqual(position(),['step','false','false']);
 assert.equal(el['trace-action-label'].textContent,'Snap');
 el.play.click();const stale=timers.at(-1);assert.deepEqual(position(),['false','step','false']);
 el.play.click();stale();assert.deepEqual(position(),['false','step','false']);
 links[1].click();stale();assert.equal(el['trace-action-label'].textContent,'Locate');
 assert.deepEqual(position(),['step','false','false']);
 el.play.click();timers.at(-1)();assert.equal(el['trace-outcome-label'].textContent,'Complete');
 links[2].click();el.play.click();assert.equal(el['trace-action-label'].textContent,'Review');
 assert.deepEqual(position(),['false','step','false']);
 el.cancel.click();assert.equal(frame.dataset.progress,'3');
 assert.equal(el['trace-outcome-label'].textContent,'Stopped');assert.deepEqual(position(),['false','false','step']);
 el.reset.click();assert.equal(el['trace-outcome-label'].textContent,'Outcome');assert.deepEqual(position(),['step','false','false']);
});
test('motion preference skips transit, not the decision, and status remains readable',()=>{
 const {el,buttons,timers}=page(true);
 el.play.click();assert.equal(el['trace-outcome-label'].textContent,'Complete');assert.equal(timers.length,0);
 buttons[2].click();el.play.click();assert.equal(el['trace-action'].attrs['aria-current'],'step');
 assert.equal(el['trace-outcome-label'].textContent,'Outcome');assert.equal(timers.length,0);
 el.allow.click();assert.equal(el['trace-outcome'].attrs['aria-current'],'step');
});
test('the landing assets are same-origin and previews do not hijack scroll or focus',()=>{
 const css=readFileSync(join(root,'site.css'),'utf8');
 assert.doesNotMatch(js,/addEventListener\(['"](?:wheel|scroll|touchmove)['"]/);
 assert.match(html,/<script defer src="vendor\/anime-4\.2\.2\.umd\.min\.js">/);
 assert.match(css,/@media \(prefers-reduced-motion:reduce\)/);
 assert.match(html,/<ol class="trace-steps" aria-label="Demo stages">/);
 assert.equal((html.match(/class="feature-preview [^"]+" aria-hidden="true"/g)||[]).length,3);
 for(const [,url] of html.matchAll(/\bsrc="([^"]+)"/g)) assert.doesNotThrow(()=>readFileSync(join(root,url)));
});
test('animations are optional, cease on pause, hide or preference change and never advance review',()=>{
 const {el,frame,buttons,timers,motion,document,animations,blips,target}=page(false,true);
 assert.equal(animations.length,0);
 el.play.click();assert.equal(animations[0].target,blips);
 el.play.click();assert.equal(animations[0].reverted,true);
 buttons[1].click();el.play.click();timers.at(-1)();
 assert.equal(animations[1].reverted,true);assert.equal(animations[2].target,target);
 document.hidden=true;document.dispatchEvent(new Event('visibilitychange'));
 assert.equal(animations[2].reverted,true);
 document.hidden=false;
 buttons[2].click();el.play.click();assert.equal(animations.length,3);assert.equal(frame.dataset.progress,'1');
 el.cancel.click();buttons[0].click();el.play.click();motion.matches=true;
 motion.dispatchEvent(Object.assign(new Event('change'),{matches:true}));
 assert.equal(animations[3].reverted,true);assert.equal(frame.dataset.progress,'2');
 el.play.click();assert.equal(animations.length,4);
});

test('the recorded Windows run is local, silent, opt-in, and explicitly identified as scripted',()=>{
  assert.match(html,/<video controls playsinline preload="none" poster="windows-pointer.webp"/);
  assert.doesNotMatch(html,/<video[^>]*(autoplay|loop)\b/);
  assert.match(html,/Earlier Windows build · Scripted input · No live microphone/);
  for (const name of ['windows-pointer.webp','windows-pointer.mp4','blue-hour.svg','glide.svg']) assert.ok(readFileSync(join(root,name)).length>100);
});
test('hero leads to the actual simulator, preserves the blue icon, and does not autoplay real footage',()=>{
 assert.match(readFileSync(join(root,'glide.svg'),'utf8'),/#206df3/);
 assert.match(readFileSync(join(root,'vendor','blue-cursor-LICENSE.txt'),'utf8'),/Copyright.*Thomas Dimson/);
 assert.match(html,/<section class="hero[^]*?<section class="demo[^]*?<section class="features/);
 assert.match(html,/class="console" data-scene="find"/);
 assert.match(html,/class="action-log"[^]*?role="status"/);
 assert.match(html,/class="guide" aria-hidden="true"/);
 assert.doesNotMatch(html,/class="story-canvas"/);
 assert.match(js,/Run only after the visitor starts an example/);
 assert.doesNotMatch(js,/firstView|autoplays once/);
});

test('the selected demo and feature cards are linked without starting a decision',()=>{
 const {el, frame, links}=page();
 assert.equal(el['example-detail'].attrs.href,'#feature-arrange');
 links[2].click();
 assert.equal(frame.dataset.scene,'review');
 assert.equal(frame.dataset.phase,'ready');
 assert.equal(frame.dataset.handoff,'1');
 assert.equal(el['example-detail'].attrs.href,'#feature-review');
 assert.equal(el['review-controls'].hidden,true);
 el.play.click();
 assert.equal(frame.dataset.phase,'awaiting');
});

test('review swaps the play controls for a safe cancellation decision in the same action area',()=>{
 const {el,frame,buttons}=page();
 buttons[2].click();el.play.click();
 assert.equal(el.cancel.focused,true);
 assert.equal(el.allow.focused,undefined);
 assert.equal(el['play-controls'].hidden,true);
 assert.equal(el['review-controls'].hidden,false);
 const e=new Event('keydown',{cancelable:true});
 Object.defineProperty(e,'key',{value:'Escape'});
 frame.dispatchEvent(e);
 assert.equal(e.defaultPrevented,true);
 assert.equal(frame.dataset.phase,'cancelled');
 assert.equal(el['play-controls'].hidden,false);
 assert.equal(el.play.focused,true);
 const ordinary=new Event('keydown',{cancelable:true});
 Object.defineProperty(ordinary,'key',{value:'Escape'});
 frame.dispatchEvent(ordinary);
 assert.equal(ordinary.defaultPrevented,false);
});

test('the status guide lists six states with matching controls and is read-only to the simulator',()=>{
 const guide=html.split('<details class="status-guide"')[1].split('</details>')[0];
 const options=[...guide.matchAll(/name="sg-status" value="([^"]+)"/g)].map(match=>match[1]);
 const examples=[...guide.matchAll(/data-status-example="([^"]+)"/g)].map(match=>match[1]);
 assert.deepEqual(options,['ready','working','paused','review','done','cancelled']);
 assert.deepEqual(options,examples);
 assert.doesNotMatch(guide,/<button|data-mode|<video|<iframe/);
 const guideJs=readFileSync(join(root,'status-guide.js'),'utf8');
 assert.doesNotMatch(guideJs,/[.]console|dispatchEvent|[.]click\(|navigator[.]mediaDevices/);
});

test('the complete critical CSS is bundled in the same HTML in source order',()=>{
 const sources=['site.css','workbench.a7329725.css','motion.css','operator-desk.70259cee.css'];
 const expected=sources.map(name=>`/* Source: ${name} */\n${readFileSync(join(root,name),'utf8').replace(/\n+$/,'')}`).join('\n\n');
 const block=html.match(/<style id="skyglide-critical-css">\n([^]*?)\n<\/style>/);
 assert.ok(block,'missing atomic CSS');
 assert.equal(block[1],expected);
 assert.doesNotMatch(html,/<link[^>]*\brel="stylesheet"/);
});
