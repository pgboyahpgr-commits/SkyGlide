(() => {
  'use strict';
  const frame = document.querySelector('.console');
  if (!frame) return;
  document.documentElement?.setAttribute('data-demo-runtime','ready');
  const get = id => document.getElementById(id);
  const choices = Array.from(frame.querySelectorAll('[data-mode]'));
  const shortcuts = document.querySelectorAll('a[data-example]');
  const play = get('play'), playBox = get('play-controls'), reviewBox = get('review-controls');
  const playLabel = get('play-text'), glyph = play.querySelector('[aria-hidden]');
  const allow = get('allow'), cancel = get('cancel');
  const feedback = get('feedback'), state = get('bar-state');
  const motion = window.matchMedia?.('(prefers-reduced-motion: reduce)');
  const motionAllowed = () => !motion?.matches && document.documentElement?.dataset.motion !== 'off';
  const stops = ['trace-request','trace-action','trace-outcome'].map(get);
  const actionLabel = get('trace-action-label'), outcomeLabel = get('trace-outcome-label');
  const traceVerb = {arrange:'Snap',find:'Locate',review:'Review'};
  const scenes = {
    arrange: {
      command:'“Snap this window left.”',
      description:'Try a common offline command. The demo moves the sample window, not anything on your computer.',
      busy:'Reading window position', progress:'Preparing to snap the sample window.',
      done:'Window snapped left', result:'The sample window is now on the left half of this demo desktop.'
    },
    find: {
      command:'“Where’s the Search button?”',
      description:'Find a control without clicking. The orange guide marks the sample Search button; your own mouse stays put.',
      busy:'Looking for Search', progress:'Looking for the Search button in the sample window.',
      done:'Search is marked', result:'The orange guide marks Search. Your pointer has not moved.'
    },
    review: {
      command:'“Walk me through snapping it left.”',
      description:'Preview a step in a sample plan. Nothing moves until you approve; cancel to leave the window where it is.',
      busy:'Waiting for your approval', progress:'Snap this window left? Choose Allow once to move it.',
      done:'Approved step completed', result:'Approved once. Only the sample window moved.'
    }
  };
  let scene = frame.dataset.scene || 'arrange', phase = 'ready', timer = null, token = 0;
  let deadline = 0, remaining = 0;
  const clock = () => window.performance?.now() ?? Date.now();

  const blips = frame.querySelectorAll('.wave i');
  let pulse = null, stageMotion = null, flight = null, ink = null;
  const guide = frame.querySelector?.('.guide');
  const signal = frame.querySelector?.('.guide-signal path');
  function clearFlight() {
    flight?.cancel();
    ink?.cancel();
    flight = ink = null;
    frame.dataset.flight = 'none';
  }
  function stopMotion() {
    pulse?.forEach(a=>a.cancel());
    stageMotion?.cancel();
    pulse = stageMotion = null;
  }
  function showMotion() {
    stopMotion();
    if (!motionAllowed() || document.hidden) return;
    if (phase === 'playing') {
      pulse = Array.from(blips,(el,i)=>el.animate(
        {scale:['1 .4','1 1','1 .4']},
        {duration:440,delay:i*52,iterations:2,easing:'ease-in-out'}));
    } else if (phase === 'done' && scene === 'find') {
      stageMotion = frame.querySelector('.faux-main em')?.animate(
        {scale:[1,1.12,1]}, {duration:430,easing:'ease-in-out'});
    }
  }
  function supersedeTimer() {
    token++;
    if (timer !== null) { clearTimeout(timer); timer = null; }
  }
  function invalidate() {
    supersedeTimer();
    deadline = remaining = 0;
    clearFlight();
  }
  function queueFinish(delay) {
    const sequence = token;
    remaining = Math.max(0,delay);
    deadline = clock()+remaining;
    timer=setTimeout(()=>{if (sequence===token) finish();}, remaining);
  }
  function draw() {
    const config = scenes[scene];
    const pending = phase === 'awaiting';
    const p = phase === 'done' ? 2 : phase === 'cancelled' ? 3 : phase === 'ready' ? 0 : 1;
    frame.dataset.scene = scene;
    frame.dataset.progress = String(p);
    frame.dataset.phase = phase;
    get('example-detail')?.setAttribute('href', '#feature-'+scene);
    frame.dataset.paused = String(phase === 'paused');
    // A display of the existing state, not a second animation clock.
    stops.forEach((stop,index) => stop?.setAttribute('aria-current', index === Math.min(p,2) ? 'step' : 'false'));
    if (actionLabel) actionLabel.textContent = traceVerb[scene];
    if (outcomeLabel) outcomeLabel.textContent = phase === 'cancelled' ? 'Stopped' : phase === 'done' ? 'Complete' : 'Outcome';
    for (const btn of choices) btn.setAttribute('aria-pressed', String(btn.dataset.mode === scene));
    get('command').textContent = config.command;
    get('scene-desc').textContent = config.description;
    reviewBox.hidden = !pending;
    if (playBox) playBox.hidden = pending;
    allow.disabled = cancel.disabled = !pending;
    play.disabled = pending;
    playLabel.textContent = ({playing:'Pause demo', paused:'Resume demo', awaiting:'Awaiting choice', done:'Replay demo', cancelled:'Replay demo'})[phase] || 'Play demo';
    if (glyph) glyph.textContent = phase === 'playing' ? 'Ⅱ' : '►';
    state.textContent = ({playing:config.busy, paused:'Demo paused', awaiting:config.busy, done:config.done, cancelled:'Step cancelled'})[phase] || 'Ready for your command';
    showMotion();
    feedback.textContent = ({playing:config.progress, paused:'Paused here. Resume to continue, or reset to start over.', awaiting:config.progress, done:config.result, cancelled:'Cancelled. The sample window stayed where it was.'})[phase] || 'No microphone or screen access in this demo.';
  }
  function reset(next = scene) {
    if (!Object.hasOwn(scenes,next)) return;
    invalidate(); scene = next; phase = 'ready'; draw();
  }
  function finish() {
    if (phase !== 'playing') return;
    invalidate(); phase = 'done'; draw();
  }
  function start() {
    invalidate();
    if (scene === 'review') {
      phase = 'awaiting'; draw(); cancel.focus({preventScroll:true});
      return;
    }
    phase = 'playing'; draw();
    if (!motionAllowed()) { finish(); return; }
    const follow = scene === 'find' && fly(token);
    // The watchdog matters if the browser discards an animation's completion callback.
    queueFinish(follow ? 1410 : 950);
  }
  function pause() {
    remaining = Math.max(0,deadline-clock());
    supersedeTimer();
    flight?.pause();
    ink?.pause();
    phase='paused';
    draw();
  }
  function resume() {
    if (phase !== 'paused') return;
    phase='playing';
    draw();
    if (!motionAllowed()) { finish(); return; }
    if (flight) {
      flight.play();
      ink?.play();
      watchArrival(flight,token);
    }
    queueFinish(remaining);
  }
  play.addEventListener('click', () => {
    if (phase === 'awaiting') return;
    if (phase === 'playing') pause(); else if (phase==='paused') resume(); else start();
  });
  function decide(approved) {
    if (phase !== 'awaiting' || scene !== 'review') return;
    invalidate(); phase = approved ? 'done' : 'cancelled'; draw();
    play.focus({preventScroll:true});
  }
  allow.addEventListener('click', () => decide(true));
  cancel.addEventListener('click', () => decide(false));
  frame.addEventListener('keydown', event => {
    if (event.key === 'Escape' && !event.defaultPrevented && phase === 'awaiting' && scene === 'review') {
      event.preventDefault();
      decide(false);
    }
  });
  get('reset').addEventListener('click', () => reset());
  for (const btn of choices) btn.addEventListener('click', () => reset(btn.dataset.mode));
  for (const a of shortcuts) a.addEventListener('click', () => {
    reset(a.dataset.example);
    const handoff = frame.dataset.handoff = String((Number(frame.dataset.handoff) || 0) + 1);
    const selected = choices.find(btn => btn.dataset.mode === scene);
    selected?.focus({preventScroll:true});
    // Native fragment navigation finishes after this handler. Refocus the
    // selected example after it without overriding the browser's scroll.
    window.requestAnimationFrame?.(() => {
      if (frame.dataset.handoff === handoff && scene === a.dataset.example && phase === 'ready') {
        selected?.focus({preventScroll:true});
      }
    });
  });
  motion?.addEventListener?.('change', event => { if (event.matches) { stopMotion(); if (phase==='paused') clearFlight(); else finish(); } });
  document.addEventListener('skyglide:motionchange',()=>{if(!motionAllowed()){stopMotion();if(phase==='playing')pause();clearFlight();}});
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) { stopMotion(); if (phase === 'playing') pause(); }
  });
  if (window.addEventListener) window.addEventListener('pagehide', () => reset());
  draw();
  function alignGuide() {
    const stage = frame.querySelector('.stage'), target = frame.querySelector('.faux-main em');
    if (!stage || !target) return false;
    const stageRect = stage.getBoundingClientRect();
    const targetRect = target.getBoundingClientRect();
    const x = targetRect.left-stageRect.left+targetRect.width*.73;
    const y = targetRect.top-stageRect.top+targetRect.height*.58;
    stage.style.setProperty('--guide-x', x+'px');
    stage.style.setProperty('--guide-y', y+'px');
    const meter = frame.querySelector('.wave');
    const art = frame.querySelector('.guide-signal');
    if (!meter || !art || !signal || !guide || !stageRect.width || !stageRect.height) return false;
    const source = meter.getBoundingClientRect();
    const sx = Math.min(source.right-stageRect.left+9, stageRect.width-25);
    const y0 = source.top-stageRect.top+source.height*.42;
    const rise = Math.max(15, Math.min(y0,y)-Math.min(56,stageRect.height*.18));
    const width = x - sx;
    const n = v => +v.toFixed(1);
    const d = `M${n(sx)} ${n(y0)} C${n(sx+width*.27)} ${n(rise)} ${n(x-width*.24)} ${n(rise+Math.max(14,(y-rise)*.35))} ${n(x)} ${n(y)}`;
    art.setAttribute('viewBox',`0 0 ${stageRect.width} ${stageRect.height}`);
    signal.setAttribute('d', d);
    guide.style.setProperty('--fly-curve', `path("${d}")`);
    return true;
  }
  function watchArrival(path,sequence) {
    path.finished.then(()=>{
      if (sequence===token && path===flight && phase==='playing' && scene==='find') finish();
    },()=>{});
  }
  function fly(current) {
    if (!guide?.animate || !signal?.animate ||
        !window.CSS?.supports('offset-path','path("M0 0 L10 10")') || !alignGuide()) return false;
    frame.dataset.flight = 'armed';
    const sweep = {duration:1240,fill:'forwards',easing:'cubic-bezier(.31,.67,.2,1)'};
    flight=guide.animate([
      {offsetDistance:'0%',opacity:0,offset:0},
      {offsetDistance:'12%',opacity:1,offset:.14},
      {offsetDistance:'100%',opacity:1,offset:1}
    ],sweep);
    ink=signal.animate([
      {strokeDashoffset:100,opacity:0,offset:0},
      {strokeDashoffset:88,opacity:.64,offset:.14},
      {strokeDashoffset:0,opacity:.55,offset:1}
    ],sweep);
    watchArrival(flight,current);
    return true;
  }
  if ('ResizeObserver' in window) {const stage=frame.querySelector('.stage');if(stage)new window.ResizeObserver(alignGuide).observe(stage);}
  alignGuide();
  window.addEventListener('resize', alignGuide);
  // Run only after the visitor starts an example; the landing stays steady on arrival.
})();

/* A read-only reference: it never queries or changes the active simulator. */
(() => {
  const guide = document.getElementById('status-guide');
  const options = document.getElementById('status-options');
  if (!guide || !options) return;
  const examples = [...guide.querySelectorAll('[data-status-example]')];
  const inputs = [...options.querySelectorAll('input[name="sg-status"]')];
  if (!inputs.length || inputs.some(input=>!examples.some(example=>example.dataset.statusExample===input.value))) return;
  const show = () => {
    const current = inputs.find(input=>input.checked)?.value;
    if (!current) return;
    for (const example of examples) example.hidden = example.dataset.statusExample !== current;
  };
  options.addEventListener('change', show);
  show();
  options.hidden = false;
})();
