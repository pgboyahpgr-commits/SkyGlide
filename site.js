(() => {
  'use strict';
  const frame = document.querySelector('.console');
  if (!frame) return;
  const get = id => document.getElementById(id);
  const choices = Array.from(frame.querySelectorAll('[data-mode]'));
  const shortcuts = document.querySelectorAll('a[data-example]');
  const play = get('play'), reviewBox = get('review-controls');
  const playLabel = get('play-text'), glyph = play.querySelector('[aria-hidden]');
  const allow = get('allow'), cancel = get('cancel');
  const feedback = get('feedback'), state = get('bar-state');
  const motion = window.matchMedia?.('(prefers-reduced-motion: reduce)');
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
      busy:'Waiting for your approval', progress:'Proposed step: snap this sample window left. Allow once or cancel.',
      done:'Approved step completed', result:'Approved once. Only the sample window moved.'
    }
  };
  let scene = 'arrange', phase = 'ready', timer = null, token = 0;
  function invalidate() {
    token++;
    if (timer !== null) { clearTimeout(timer); timer = null; }
  }
  function draw() {
    const config = scenes[scene];
    const pending = phase === 'awaiting';
    const p = phase === 'done' ? 2 : phase === 'cancelled' ? 3 : phase === 'ready' ? 0 : 1;
    frame.dataset.scene = scene;
    frame.dataset.progress = String(p);
    frame.dataset.paused = String(phase === 'paused');
    // A display of the existing state, not a second animation clock.
    stops.forEach((stop,index) => stop?.setAttribute('aria-current', index === Math.min(p,2) ? 'step' : 'false'));
    if (actionLabel) actionLabel.textContent = traceVerb[scene];
    if (outcomeLabel) outcomeLabel.textContent = phase === 'cancelled' ? 'Stopped' : phase === 'done' ? 'Complete' : 'Outcome';
    for (const btn of choices) btn.setAttribute('aria-pressed', String(btn.dataset.mode === scene));
    get('command').textContent = config.command;
    get('scene-desc').textContent = config.description;
    reviewBox.hidden = !pending;
    allow.disabled = cancel.disabled = !pending;
    play.disabled = pending;
    playLabel.textContent = ({playing:'Pause demo', paused:'Resume demo', awaiting:'Awaiting choice', done:'Replay demo', cancelled:'Replay demo'})[phase] || 'Play demo';
    if (glyph) glyph.textContent = phase === 'playing' ? 'Ⅱ' : '▶';
    state.textContent = ({playing:config.busy, paused:'Demo paused', awaiting:config.busy, done:config.done, cancelled:'Step cancelled'})[phase] || 'Ready for your command';
    feedback.textContent = ({playing:config.progress, paused:'Animation paused. Resume or reset the demo.', awaiting:config.progress, done:config.result, cancelled:'Cancelled. The sample window stayed where it was.'})[phase] || 'No microphone or screen access in this demo.';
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
      phase = 'awaiting'; draw(); allow.focus({preventScroll:true});
      return;
    }
    phase = 'playing'; draw();
    if (motion?.matches) { finish(); return; }
    const current = token;
    timer = setTimeout(() => { if (current === token) finish(); }, 950);
  }
  function pause() { invalidate(); phase = 'paused'; draw(); }
  play.addEventListener('click', () => {
    if (phase === 'awaiting') return;
    if (phase === 'playing') pause(); else start();
  });
  function decide(approved) {
    if (phase !== 'awaiting' || scene !== 'review') return;
    invalidate(); phase = approved ? 'done' : 'cancelled'; draw();
    play.focus({preventScroll:true});
  }
  allow.addEventListener('click', () => decide(true));
  cancel.addEventListener('click', () => decide(false));
  get('reset').addEventListener('click', () => reset());
  for (const btn of choices) btn.addEventListener('click', () => reset(btn.dataset.mode));
  for (const a of shortcuts) a.addEventListener('click', () => {
    reset(a.dataset.example);
    choices.find(btn => btn.dataset.mode === scene)?.focus({preventScroll:true});
    // The native fragment link still navigates to #demo.
  });
  motion?.addEventListener?.('change', event => { if (event.matches) finish(); });
  document.addEventListener('visibilitychange', () => { if (document.hidden && phase === 'playing') pause(); });
  if (window.addEventListener) window.addEventListener('pagehide', () => reset());
  draw();
})();
