/* This layer illustrates existing states. It never chooses or runs a command. */
(() => {
  const media = window.matchMedia('(prefers-reduced-motion: reduce)');
  const toggle = document.getElementById('motion-toggle');
  const root = document.documentElement;
  const demo = document.querySelector('.console');
  if (!toggle || !demo) return;
  let quiet = false;
  try { quiet = localStorage.getItem('skyglide-motion') === 'off'; } catch {}
  const seen = new WeakSet();
  const cards = [...document.querySelectorAll('[data-motion-example]')];
  let responseMotion, handoffMotion;
  const permitted = () => !quiet && !media.matches && !document.hidden;
  function showMotion() {
    const effective = !quiet && !media.matches;
    root.dataset.motion = effective ? 'on' : 'off';
    toggle.hidden = false;
    toggle.disabled = media.matches;
    toggle.setAttribute('aria-pressed', String(effective));
    const label = toggle.querySelector('span');
    label.textContent = media.matches ? 'Motion off (device)' : effective ? 'Motion on' : 'Motion off';
    if (!effective) stop();
    document.dispatchEvent(new Event('skyglide:motionchange'));
  }
  function stop() {
    responseMotion?.cancel();
    handoffMotion?.cancel();
    for (const card of cards) card.removeAttribute('data-motion-playing');
  }
  toggle.addEventListener('click', () => { quiet = !quiet;
    try { localStorage.setItem('skyglide-motion',quiet?'off':'on'); } catch {}
    showMotion(); });
  media.addEventListener?.('change', showMotion);
  showMotion();

  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(entries => {
      for (const entry of entries) {
        const {target} = entry;
        if (!entry.isIntersecting) {
          target.removeAttribute('data-motion-playing');
          continue;
        }
        if (!permitted() || seen.has(target)) continue;
        seen.add(target);
        target.setAttribute('data-motion-playing', '');
      }
    }, {threshold:.56});
    for (const card of cards) observer.observe(card);
    window.addEventListener('pagehide', () => observer.disconnect());
  }
  if ('MutationObserver' in window && typeof demo.animate === 'function') {
    const response = demo.querySelector('.action-log');
    const command = demo.querySelector('.command');
    const receive = new MutationObserver(records => {
      if (!permitted()) return;
      if (records.some(r => r.attributeName === 'data-handoff')) {
        handoffMotion?.cancel();
        handoffMotion = command.animate([
          {transform:'translateY(-5px)',opacity:.74},
          {transform:'none',opacity:1}
        ],{duration:460,easing:'cubic-bezier(.18,.77,.28,1)'});
      }
      if (records.some(r => r.attributeName === 'data-phase') &&
          ['done','cancelled','awaiting'].includes(demo.dataset.phase)) {
        responseMotion?.cancel();
        responseMotion = response.animate([
          {transform:'translateY(4px)',opacity:.76},
          {transform:'none',opacity:1}
        ],{duration:350,easing:'cubic-bezier(.2,.75,.25,1)'});
      }
    });
    receive.observe(demo,{attributes:true,attributeFilter:['data-handoff','data-phase']});
    window.addEventListener('pagehide',()=>receive.disconnect());
  }
  document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});
  window.addEventListener('pagehide',stop);
})();
