// The demo never requests access to the microphone or the desktop.
(() => {
  const root = document.documentElement;
  const links = document.querySelectorAll('.hero-ctas a, .platforms .btn');
  const running = new Set();
  function animate(element, frames, options) {
    if (root.dataset.motion !== 'on' || !element.animate) return;
    const effect = element.animate(frames, options);
    running.add(effect);
    effect.onfinish = effect.oncancel = () => running.delete(effect);
  }
  for (const link of links) {
    link.addEventListener('click', () => {
      animate(link, {scale:[1,.96,1.025,1]}, {duration:350,easing:'ease-out'});
    });
  }
  if ('IntersectionObserver' in window) {
    const cards = document.querySelectorAll('.platforms article, .questions details');
    const reveal = new IntersectionObserver(entries => {
      let i = 0;
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        reveal.unobserve(entry.target);
        animate(entry.target,{opacity:[.45,1],translate:['0 16px','0 0']},
          {duration:470,delay:i++ * 65,easing:'cubic-bezier(.2,.7,.2,1)',fill:'backwards'});
      }
    }, {threshold:.15});
    cards.forEach(card => reveal.observe(card));
  }
  document.addEventListener('skyglide:motionchange', () => {
    if (root.dataset.motion === 'off') for (const effect of running) effect.cancel();
  });
})();
