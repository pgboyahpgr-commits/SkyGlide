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
