/* Finite visual beats. The site and all product controls remain usable without this layer. */
(() => {
  const figure = document.querySelector('.flight');
  const replay = document.getElementById('replay-art');
  if (!figure || !replay || typeof window.matchMedia !== 'function') return;
  const preference = window.matchMedia('(prefers-reduced-motion: reduce)');
  const anime = window.anime;
  let active = [], observer;
  function stop() {
    for (const animation of active) animation.revert();
    active = [];
    figure.dataset.moving = 'false';
  }
  function launch() {
    stop();
    if (!anime?.animate || preference.matches || document.hidden) return;
    figure.dataset.moving = 'true';
    const mark = figure.querySelector('.airfoil');
    const pulse = figure.querySelector('.signal-packet');
    active = [
      anime.animate(mark, { scale:[1.05,1.0],translateY:['1.2%','0%'], duration:1670,ease:'outCubic' }),
      anime.animate(pulse, { strokeDashoffset:[3,-100],duration:2400,ease:'inOutSine',onComplete(){
        figure.dataset.moving = 'false';
      } })
    ];
  }
  function sync() {
    stop(); observer?.disconnect();
    const enabled = !!anime?.animate && !preference.matches;
    replay.hidden = !enabled;
    if (!enabled || document.hidden) return;
    if ('IntersectionObserver' in window) {
      observer = new IntersectionObserver(entries => {
        for (const entry of entries) {
          if (!entry.isIntersecting) continue;
          observer.unobserve(entry.target);
          if (!preference.matches && !document.hidden) {
            if (entry.target === figure) launch();
            else {
              const item=entry.target;
              item.classList.remove('seen');
              item.classList.add('seen');
            }
          }
        }
      },{threshold:.12});
      [figure,...document.querySelectorAll('.reveal')].forEach(x=>observer.observe(x));
    } else launch();
  }
  replay.addEventListener('click', launch);
  preference.addEventListener?.('change',sync);
  document.addEventListener('visibilitychange',()=>{ if (document.hidden) stop(); });
  window.addEventListener('pagehide',()=>{ stop();observer?.disconnect(); });
  sync();
})();
