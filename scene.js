/* Three finite, optional visual beats. This illustration never asks for device access. */
(() => {
 const scene=document.querySelector('.story');
 if(!scene || !window.matchMedia) return;
 const tools=scene.querySelector('.story-tools'),buttons=[...scene.querySelectorAll('[data-beat-button]')],replay=document.getElementById('story-replay');
 const label=scene.querySelector('.eyelabel'),caption=document.getElementById('story-caption'),motion=window.matchMedia('(prefers-reduced-motion: reduce)');
 const lines=['You ask where Search is.','SkyGlide points across the window.','Search is marked. Your mouse never moved.'];
 let pending=[],effects=[],played=false,serial=0;
 const stop=()=>{serial++;pending.forEach(clearTimeout);pending=[];effects.forEach(x=>x.revert());effects=[];};
 const show=n=>{
  scene.dataset.beat=String(n);caption.textContent=lines[n];label.textContent='SCENE STUDY　0'+(n+1)+' / 03';
  buttons.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===n)));
  if(!motion.matches && !document.hidden && window.anime?.animate){
   const nodes=n===0?scene.querySelectorAll('.s-ask i'):n===2?[scene.querySelector('.s-search')]:[];
   if(nodes.length) effects.push(window.anime.animate(nodes,n===0?{scaleY:[.55,1.3,1],duration:650,delay:window.anime.stagger(50),ease:'inOutSine'}:{scale:[1,1.08,1],ease:'inOutSine',duration:480}));
  }
 };
 function place(){
  const frame=scene.querySelector('.story-canvas'),win=scene.querySelector('.s-window'),target=scene.querySelector('.s-search');
  // Offset coordinates avoid sampling the animated window transform mid-flight.
  const scale=window.devicePixelRatio||1;
  const round=n=>Math.round(n*scale)/scale;
  let x=0,y=0,node=target;
  while(node && node!==frame){x+=node.offsetLeft;y+=node.offsetTop;node=node.offsetParent;}
  if(node!==frame)return;
  scene.style.setProperty('--mark-x',round(x+target.offsetWidth*.67)+'px');
  scene.style.setProperty('--mark-y',round(y+target.offsetHeight*.6)+'px');
 }
 if('ResizeObserver' in window){new ResizeObserver(place).observe(scene.querySelector('.story-canvas'));}
 place();window.addEventListener('resize',place);
 function run(){stop();if(motion.matches || document.hidden)return;const key=serial;show(0);[1,2].forEach((v,i)=>pending.push(setTimeout(()=>{if(key===serial && !motion.matches&&!document.hidden)show(v);},[1370,2950][i])));}
 tools.hidden=false;replay.hidden=motion.matches;buttons.forEach((b,i)=>b.addEventListener('click',()=>{played=true;stop();show(i);}));replay.addEventListener('click',()=>{played=true;run();});
 let io;
 if('IntersectionObserver' in window){io=new IntersectionObserver(entries=>{for(const e of entries){if(e.isIntersecting){if(e.target===scene&&!played&&!motion.matches&&!document.hidden){played=true;run();}else if(e.target!==scene)e.target.classList.add('seen');}else if(e.target===scene)stop();}}, {threshold:.2});[scene,...document.querySelectorAll('.reveal')].forEach(el=>io.observe(el));}
 motion.addEventListener?.('change',()=>{stop();replay.hidden=motion.matches;});
 document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});window.addEventListener('pagehide',()=>{stop();io?.disconnect();});
})();
