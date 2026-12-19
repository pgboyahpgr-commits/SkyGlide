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

// Isolated examples. This component has no bridge to Android, speech or external sites.
;(() => {
  const area = document.querySelector('#android')
  if (!area) return
  const examples = [...area.querySelectorAll('[data-sample]')]
  const controls = area.querySelector('.phone-controls')
  const result = area.querySelector('#phone-result')
  const replies = {
    math: ['18 × 4 = 72'],
    timer: ['Set a 5-minute timer in Clock?', 'Clock would open here.'],
    camera: ['Open Camera?', 'Camera would open here.']
  }
  let current = examples[0]
  let effect
  function present(answer, review) {
    result.textContent = answer
    controls.hidden = !review
    effect?.cancel()
    if (document.documentElement.dataset.motion === 'on' && result.animate) {
      effect = result.animate([{opacity: .35, transform:'translateY(5px)'}, {opacity: 1, transform:'none'}],
                              {duration: 240, easing: 'cubic-bezier(.2,.7,.2,1)'})
    }
  }
  examples.forEach(button => button.addEventListener('click', () => {
    current = button
    examples.forEach(other => other.setAttribute('aria-pressed', String(other === button)))
    area.querySelector('#phone-goal').textContent = button.textContent
    const messages = replies[button.dataset.sample]
    present(messages[0], messages.length > 1)
  }))
  function finish(approved) {
    if (controls.hidden) return
    current.focus({preventScroll: true})
    present(approved ? replies[current.dataset.sample][1] : 'Cancelled. Nothing opened.', false)
  }
  area.querySelector('#phone-confirm').addEventListener('click', () => finish(true))
  area.querySelector('#phone-cancel').addEventListener('click', () => finish(false))
  document.addEventListener('skyglide:motionchange', () => effect?.cancel())
})()
