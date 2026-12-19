// The sky is an illustration only. The desktop simulator has its own user-initiated controls.
(() => {
  const $ = selector => document.querySelector(selector);
  const hero = $('.hero'), air = $('.airspace'), sky = $('.sky');
  const flier = $('.flyer'), buddy = $('.buddy'), path = $('#route');
  const blink = $('.blink'), levels = [...document.querySelectorAll('.levels i')];
  const phrase = $('.phrase'), arrival = $('.arrival'), mark = $('.arrival path');
  const dots = [...document.querySelectorAll('.example-nav button')];
  const toggle = $('#sky-motion'), setting = $('#motion-toggle');
  const media = matchMedia('(prefers-reduced-motion: reduce)');
  const examples = [
    ['“Where’s the Search button?”','Search'],
    ['“Move this window left.”','Window'],
    ['“Circle Search.”','Search']
  ];
  const duration = 7200, clamp = t => Math.min(1,Math.max(0,t));
  const ease = t => 1 - Math.pow(1-clamp(t),3);
  let choice=0, clock=0, previous=0, frame=0, onscreen=true;
  let w,h,total,points=[], manualUntil=0, targetX=0,targetY=0, x=0,y=0;
  const moving = () => !media.matches && document.documentElement.dataset.motion !== 'off';
  function measure(){
    w=air.clientWidth; h=air.clientHeight;
    const small=innerWidth<=740, mid=innerWidth<=900;
    path.setAttribute('d',small
      ? 'M-80 119 C170 183 572 15 263 46 C46 88 158 186 565 138 S900 77 1109 74'
      : mid ? 'M-70 165 C140 345 506 110 362 66 C220 22 218 281 598 255 S1011 92 1195 74'
      : 'M-70 166 C160 321 484 153 365 80 C254 10 213 265 585 256 S974 115 1066 86');
    total=path.getTotalLength();
    points=Array.from({length:241},(_,i)=>path.getPointAtLength(i/240*total));
  }
  function select(i,manual){
    choice=i;clock=0;
    if(manual) manualUntil=performance.now()+duration*2;
    const [command,response]=examples[choice];
    phrase.textContent=command;
    $('.utterance').setAttribute('aria-label',command+' Show the next example voice command');
    $('.target').textContent=response;
    air.dataset.example=String(choice);
    dots.forEach((dot,n)=>dot.setAttribute('aria-pressed',String(i===n)));
    if(moving()) {
      phrase.getAnimations().forEach(a=>a.cancel());
      phrase.animate([{opacity:.25,transform:'translateY(6px)'},{opacity:1,transform:'none'}],{duration:390,easing:'ease-out'});
      draw(0);
    }else still();
  }
  function draw(t){
    const progress=1-Math.pow(1-clamp(t/2280),1.65);
    const f=progress*240, j=Math.min(239,Math.floor(f));
    const p=points[j],q=points[j+1];
    const drift=clamp((t-1650)/850), end=clamp((t-6570)/600);
    const px=(p.x+(q.x-p.x)*(f-j))/1440,py=(p.y+(q.y-p.y)*(f-j))/320;
    // Bank in the direction of travel as the companion follows the curve.
    const slope=Math.atan2((q.y-p.y)*h/320,Math.abs(q.x-p.x)*w/1440);
    const tilt=(slope*18+Math.sin(progress*Math.PI*4)*7)*(1-drift);
    hero.style.setProperty('--drift', (x*17)+'px');
    hero.style.setProperty('--rise', Math.min(32,scrollY*.08)+'px');
    flier.style.transform='translate3d('+((px-1)*w+Math.sin(t/700)*drift*5)+'px,'+((py-1)*h+Math.cos(t/580)*drift*6-42*end*end)+'px,0) rotate('+(tilt+Math.sin(t/540)*5)+'deg) scale('+(.66+.34*ease(progress*1.3))+')';
    if(!flier.style.top){flier.style.top='100%';flier.style.left='100%';}
    flier.style.opacity=String((1-end)*clamp(t/240));
    path.style.strokeDashoffset=String(1-progress);
    path.style.opacity=String((1-end)*(.9-.42*drift));
    blink.style.transform='scaleY('+(1-.92*Math.max(0,1-Math.abs(t-4240)/112))+')';
    const arrive=ease((t-1950)/570),leave=clamp((t-5590)/510);
    arrival.style.opacity=String(arrive*(1-leave));
    const shift=choice===1?-Math.min(70,w*.09)*ease((t-2710)/815):0;
    arrival.style.transform='translate('+shift+'px,'+((1-arrive)*13-leave*7)+'px) scale('+(.87+.13*arrive)+')';
    mark.style.strokeDashoffset=String(1-ease((t-2460)/1160));
    const speaking=.12+.88*(1-clamp((t-1870)/790));
    for(let i=0;i<levels.length;i++){
      const note=(Math.sin(t*.013+i*1.35)+Math.cos(i*.9+t*.009))*0.22;
      levels[i].style.transform='scaleY('+(.32+speaking*(.56+note))+')';
    }
  }
  function tick(now){
    if(!moving()||!onscreen||document.hidden){frame=0;return}
    const dt=previous?Math.min(120,now-previous):0;
    if(dt>=12||!previous){
      previous=now;clock+=dt;
      if(clock>=duration){ if(now<manualUntil) clock=0; else select((choice+1)%examples.length,false); }
      // Approach the cursor at the same speed on slow and fast displays.
      const follow = 1 - Math.exp(-dt / 175);
      x+=(targetX-x)*follow;y+=(targetY-y)*follow;
      sky.style.setProperty('--sx',(x*10)+'px');
      sky.style.setProperty('--sy',(y*7+Math.min(12,scrollY*.043))+'px');
      buddy.style.setProperty('--eyeX',(-2+x*3.5)+'px');
      buddy.style.setProperty('--eyeY',(y*3)+'px');
      draw(clock);
    }
    frame=requestAnimationFrame(tick)
  }
  function still(){
    [flier,blink,path,arrival,mark,sky,buddy,...levels].forEach(el=>el.removeAttribute('style'));
    phrase.getAnimations().forEach(a=>a.cancel());
    arrival.style.opacity='1';
    hero.style.removeProperty('--drift'); hero.style.removeProperty('--rise');
  }
  function update(){
    cancelAnimationFrame(frame);frame=0;previous=0;
    toggle.hidden=media.matches;
    toggle.setAttribute('aria-label',moving()?'Pause page motion':'Resume page motion');
    if(!moving()){
      still();
      document.querySelectorAll('[data-lift]').forEach(el=>el.getAnimations().forEach(a=>a.cancel()));
    }else if(onscreen&&!document.hidden){draw(clock);frame=requestAnimationFrame(tick)}
  }
  measure();
  select(0,false);
  if('ResizeObserver' in window)new ResizeObserver(measure).observe(air);
  else window.addEventListener('resize',measure);
  if('IntersectionObserver' in window){
    new IntersectionObserver(([e])=>{onscreen=e.isIntersecting;update()}).observe(hero);
    const reveal=new IntersectionObserver(entries=>{
      for(const e of entries)if(e.isIntersecting){
        reveal.unobserve(e.target);
        if(moving())e.target.animate([{opacity:.44,transform:'translateY(28px)'},{opacity:1,transform:'none'}],{duration:730,easing:'cubic-bezier(.18,.71,.23,1)'});
      }
    },{threshold:.08});
    document.querySelectorAll('.try-heading,.console,.section-lead,.card,.film-copy,.film,.privacy-inner,.faq,.finish>div').forEach(el=>{el.dataset.lift='';reveal.observe(el)});
  }
  hero.addEventListener('pointermove',e=>{
    if(e.pointerType!=='mouse'||!moving())return;
    targetX=2*e.clientX/innerWidth-1;targetY=2*e.clientY/innerHeight-1;
  });
  hero.addEventListener('pointerleave',()=>{targetX=targetY=0});
  $('.utterance').addEventListener('click',()=>select((choice+1)%examples.length,true));
  dots.forEach((b,i)=>b.addEventListener('click',()=>select(i,true)));
  toggle.addEventListener('click',()=>setting.click());
  document.addEventListener('skyglide:motionchange',update);
  document.addEventListener('visibilitychange',update);
  window.addEventListener('pageshow',update);
  window.addEventListener('pagehide',()=>cancelAnimationFrame(frame));
  update();
})();

(() => {
  const button=document.querySelector('#mobile-menu'), nav=document.querySelector('#top-nav');
  const expand = show => {
    button.setAttribute('aria-expanded',String(show));
    button.setAttribute('aria-label',show?'Close menu':'Open menu');
    nav.classList.toggle('expanded',show);
    if(show)nav.querySelector('a').focus({preventScroll:true});
  };
  button.hidden=false;
  button.addEventListener('click',()=>expand(!nav.classList.contains('expanded')));
  document.addEventListener('click',e=>{if(!button.contains(e.target)) expand(false)});
  document.addEventListener('keydown',e=>{
    if(e.key==='Escape' && nav.classList.contains('expanded')){expand(false);button.focus()}
  });
  document.addEventListener('focusin',e=>{if(!e.target.closest('.top'))expand(false)});
  matchMedia('(max-width:740px)').addEventListener('change',()=>expand(false));
})();
